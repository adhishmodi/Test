"""Fail-closed ignored-region masking for the pinned YOLOX-S loss."""
from __future__ import annotations

YOLOX_SOURCE_COMMIT = "e1052df71842031413f6030723c3607b839c80ce"
try:
    import torch
except ImportError:  # pragma: no cover
    torch = None
try:
    from yolox.models.yolo_head import YOLOXHead as _YOLOXHead
except ImportError:
    _YOLOXHead = None


def build_anchor_ignore_mask(x_shifts, y_shifts, expanded_strides, ignore_boxes):
    """Build [batch, anchors] mask from YOLOX anchor-centre geometry."""
    if torch is None:
        raise RuntimeError("PyTorch is required for ignore-region masking")
    if not x_shifts or not (len(x_shifts) == len(y_shifts) == len(expanded_strides)):
        raise ValueError("YOLOX shift/stride level counts must match and be non-empty")
    xs, ys, ss = [], [], []
    for x, y, stride in zip(x_shifts, y_shifts, expanded_strides):
        if x.ndim != 2 or y.ndim != 2 or stride.ndim != 2:
            raise ValueError("YOLOX shift/stride tensors must be rank two")
        if x.shape != y.shape or x.shape != stride.shape or x.shape[0] != 1:
            raise ValueError("YOLOX shifts and strides must have matching [1, anchors] shapes")
        xs.append(x); ys.append(y); ss.append(stride)
    if not ignore_boxes:
        raise ValueError("One ignore-box collection is required per batch image")
    x, y, stride = torch.cat(xs, 1)[0], torch.cat(ys, 1)[0], torch.cat(ss, 1)[0]
    cx, cy = (x + 0.5) * stride, (y + 0.5) * stride
    mask = torch.zeros((len(ignore_boxes), x.numel()), dtype=torch.bool, device=x.device)
    for batch_index, boxes in enumerate(ignore_boxes):
        boxes = torch.as_tensor(boxes, dtype=cx.dtype, device=x.device).reshape(-1, 4)
        if not boxes.numel():
            continue
        if not bool(torch.isfinite(boxes).all().item()):
            raise ValueError("Ignore boxes must be finite")
        x1, y1, x2, y2 = boxes.unbind(1)
        if not bool(((x2 > x1) & (y2 > y1)).all().item()):
            raise ValueError("Ignore boxes must have positive width and height")
        inside = ((cx[None, :] > x1[:, None]) & (cx[None, :] < x2[:, None])
                  & (cy[None, :] > y1[:, None]) & (cy[None, :] < y2[:, None]))
        mask[batch_index] = inside.any(0)
    return mask


class _IgnoreMaskedBCE(torch.nn.Module if torch is not None else object):
    """Mask only the first, pinned-YOLOX objectness BCE invocation."""
    def __init__(self, criterion, ignore_mask):
        if torch is not None:
            super().__init__()
        self.criterion, self.ignore_mask = criterion, ignore_mask
        self.calls = self.objectness_calls = 0

    def forward(self, inputs, targets):
        self.calls += 1
        if inputs.ndim != 2 or inputs.shape != targets.shape:
            raise RuntimeError("Pinned YOLOX BCE received an unexpected tensor shape")
        if self.calls == 1:
            expected = (self.ignore_mask.numel(), 1)
            if tuple(inputs.shape) != expected:
                raise RuntimeError(f"Fail-closed: expected objectness BCE {expected}, got {tuple(inputs.shape)}")
            self.objectness_calls += 1
            losses = self.criterion(inputs, targets)
            ignored_negative = self.ignore_mask.reshape(-1, 1) & targets.eq(0)
            return losses.masked_fill(ignored_negative, 0.0)
        if self.calls == 2:
            if inputs.shape[1] != 4:
                raise RuntimeError("Fail-closed: expected four-class foreground classification BCE")
            return self.criterion(inputs, targets)
        raise RuntimeError("Fail-closed: unexpected extra YOLOX BCE invocation")


if _YOLOXHead is not None:
    class IgnoreAwareYOLOXHead(_YOLOXHead):
        """Pinned YOLOXHead with ignored regions excluded from negative objectness."""
        def __init__(self, *args, **kwargs):
            super().__init__(*args, **kwargs)
            self._ignore_boxes = None
        def set_ignore_boxes(self, boxes):
            self._ignore_boxes = list(boxes)
        def clear_ignore_boxes(self):
            self._ignore_boxes = None
        def get_losses(self, imgs, x_shifts, y_shifts, expanded_strides,
                       labels, outputs, origin_preds, dtype):
            boxes = self._ignore_boxes
            if boxes is None:
                return super().get_losses(imgs, x_shifts, y_shifts, expanded_strides,
                                          labels, outputs, origin_preds, dtype)
            if len(boxes) != outputs.shape[0]:
                raise ValueError("One ignore-box collection is required per batch image")
            mask = build_anchor_ignore_mask(x_shifts, y_shifts, expanded_strides, boxes)
            original = self.bcewithlog_loss
            wrapper = _IgnoreMaskedBCE(original, mask)
            self.bcewithlog_loss = wrapper
            try:
                losses = super().get_losses(imgs, x_shifts, y_shifts, expanded_strides,
                                            labels, outputs, origin_preds, dtype)
                if wrapper.calls != 2 or wrapper.objectness_calls != 1:
                    raise RuntimeError("Pinned YOLOX loss path did not invoke objectness and classification BCE exactly once")
                return losses
            finally:
                self.bcewithlog_loss = original
                self.clear_ignore_boxes()
else:
    class IgnoreAwareYOLOXHead:
        def __init__(self, *args, **kwargs):
            raise RuntimeError("Clone YOLOX at pinned commit " + YOLOX_SOURCE_COMMIT)


def attach_ignore_aware_yolox_s_head(model, exp):
    """Derive head architecture from the actual backbone and experiment."""
    if _YOLOXHead is None or torch is None:
        raise RuntimeError("YOLOX and PyTorch are required; use commit " + YOLOX_SOURCE_COMMIT)
    original, backbone = getattr(model, "head", None), getattr(model, "backbone", None)
    if not isinstance(original, _YOLOXHead):
        raise TypeError("model.head must be the pinned YOLOXHead")
    channels = getattr(backbone, "in_channels", None)
    width = getattr(exp, "width", None)
    if channels is None or width is None:
        raise ValueError("Cannot derive YOLOX channels/width from backbone/experiment metadata")
    channels, width = list(channels), float(width)
    if not original.stems:
        raise ValueError("YOLOX head has no feature stems")
    def activation_name(module):
        if isinstance(module, torch.nn.SiLU):
            return "silu"
        if isinstance(module, torch.nn.ReLU):
            return "relu"
        if isinstance(module, torch.nn.LeakyReLU):
            return "lrelu"
        raise ValueError(f"Unsupported YOLOX activation module: {type(module).__name__}")
    stem_activation = activation_name(original.stems[0].act)
    first_cls_block = original.cls_convs[0][0]
    depthwise = hasattr(first_cls_block, "dconv") and hasattr(first_cls_block, "pconv")
    cls_activation_module = (
        first_cls_block.dconv.act if depthwise else first_cls_block.act
    )
    act = activation_name(cls_activation_module)
    if stem_activation != act:
        raise ValueError("YOLOX stem and head activation configurations differ")
    if not channels or width <= 0 or len(channels) != len(original.stems) or len(channels) != len(original.strides):
        raise ValueError("YOLOX backbone channels, head stems and strides do not align")
    if int(exp.num_classes) != 4 or int(original.num_classes) != 4:
        raise ValueError("Set exp.num_classes=4 before exp.get_model()")
    for i, (base_channels, stem) in enumerate(zip(channels, original.stems)):
        conv = getattr(stem, "conv", None)
        if conv is None or int(conv.in_channels) != int(int(base_channels) * width):
            raise ValueError(f"Unsupported YOLOX stem architecture at level {i}")
        block = original.cls_convs[i][0]
        block_depthwise = hasattr(block, "dconv") and hasattr(block, "pconv")
        block_act = block.dconv.act if block_depthwise else block.act
        if block_depthwise != depthwise or activation_name(block_act) != act:
            raise ValueError(f"Inconsistent YOLOX head configuration at feature level {i}")
    model.head = IgnoreAwareYOLOXHead(
        num_classes=4, width=width, strides=list(original.strides),
        in_channels=channels, act=str(act), depthwise=bool(depthwise),
    )
    model.head.use_l1 = original.use_l1
    model.head.decode_in_inference = original.decode_in_inference
    # Match the pinned YOLOX experiment's model-wide BatchNorm initialization.
    for module in model.head.modules():
        if isinstance(module, torch.nn.BatchNorm2d):
            module.eps, module.momentum = 1e-3, 0.03
    model.head.initialize_biases(1e-2)
    return model


def forward_with_ignore_regions(model, images, targets, ignore_boxes):
    head = getattr(model, "head", None)
    if not isinstance(head, IgnoreAwareYOLOXHead):
        raise TypeError("model.head must be IgnoreAwareYOLOXHead")
    head.set_ignore_boxes(ignore_boxes)
    try:
        return model(images, targets)
    finally:
        head.clear_ignore_boxes()


def select_smoke_samples(dataset, batch_size=2, max_scan=512):
    """Select distinct samples containing both a positive target and ignored box."""
    if batch_size < 2 or len(dataset) < batch_size:
        raise ValueError("batch_size must be at least two and fit the selected split")
    cached, positive, ignored = [], None, None
    for index in range(min(len(dataset), max_scan)):
        sample = dataset[index]
        cached.append(sample)
        if positive is None and len(sample["targets"]):
            positive = sample
        if ignored is None and len(sample["ignore_boxes"]):
            ignored = sample
        if positive is not None and ignored is not None and len(cached) >= batch_size:
            break
    if positive is None or ignored is None:
        raise ValueError("Could not find both a positive and ignored-region sample")
    selected = [positive]
    if ignored["image_id"] != positive["image_id"]:
        selected.append(ignored)
    for sample in cached:
        if len(selected) >= batch_size:
            break
        if all(sample["image_id"] != item["image_id"] for item in selected):
            selected.append(sample)
    if len(selected) < batch_size:
        raise ValueError("Could not collect enough distinct smoke-test samples")
    return selected[:batch_size]


def run_backward_smoke(model, dataset, device="cpu", batch_size=2):
    """Run one real-data forward/loss/backward smoke; no optimizer step."""
    if torch is None:
        raise RuntimeError("PyTorch is required")
    samples = select_smoke_samples(dataset, batch_size=batch_size)
    batch = dataset.collate_fn(samples)
    images, targets = batch["images"].to(device), batch["targets"].to(device)
    boxes = [item.to(device) for item in batch["ignore_boxes"]]
    model = model.to(device).train()
    model.zero_grad(set_to_none=True)
    losses = forward_with_ignore_regions(model, images, targets, boxes)
    if not bool(torch.isfinite(losses[0]).item()):
        raise AssertionError("YOLOX total loss is not finite")
    losses[0].backward()
    grads = [p.grad for p in model.parameters() if p.requires_grad and p.grad is not None]
    if not grads or not all(bool(torch.isfinite(g).all().item()) for g in grads):
        raise AssertionError("YOLOX backward produced missing or non-finite gradients")
    report = {
        "status": "PASS", "batch_size": int(images.shape[0]),
        "image_tensor_shape": list(images.shape), "target_tensor_shape": list(targets.shape),
        "image_ids": [s["image_id"] for s in samples],
        "target_object_counts": [len(s["targets"]) for s in samples],
        "ignored_box_counts": [len(s["ignore_boxes"]) for s in samples],
        "loss_components": [float(v.detach().cpu()) if hasattr(v, "detach") else float(v) for v in losses[:5]],
        "foreground_ratio": float(losses[5]), "gradient_tensors": len(grads),
        "optimizer_steps": 0, "parameter_updates": False,
        "checkpoint_downloaded": False, "training_performed": False,
    }
    model.zero_grad(set_to_none=True)
    return report
