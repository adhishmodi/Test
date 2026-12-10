"""Ignore-region masking for the pinned YOLOX-S loss implementation."""
from __future__ import annotations

YOLOX_SOURCE_COMMIT = "e1052df71842031413f6030723c3607b839c80ce"

try:
    import torch
except ImportError:  # pragma: no cover
    torch = None

try:
    from yolox.models.yolo_head import YOLOXHead as _YOLOXHead
except ImportError:  # Unit tests can run without installing upstream YOLOX.
    _YOLOXHead = None


def build_anchor_ignore_mask(x_shifts, y_shifts, expanded_strides, ignore_boxes):
    """Build [batch, anchors] mask using YOLOX's exact anchor-centre geometry."""
    if torch is None:
        raise RuntimeError("PyTorch is required for ignore-region masking")
    if not (len(x_shifts) == len(y_shifts) == len(expanded_strides)):
        raise ValueError("YOLOX shift/stride level counts must match")
    x, y, strides = (
        torch.cat(values, dim=1)
        for values in (x_shifts, y_shifts, expanded_strides)
    )
    if x.shape != y.shape or x.shape != strides.shape:
        raise ValueError("YOLOX shifts and strides must have matching shapes")
    cx, cy = (x + 0.5) * strides, (y + 0.5) * strides
    mask = torch.zeros((len(ignore_boxes), x.shape[1]), dtype=torch.bool, device=x.device)
    for batch_index, boxes in enumerate(ignore_boxes):
        boxes = torch.as_tensor(boxes, dtype=cx.dtype, device=x.device).reshape(-1, 4)
        if not boxes.numel():
            continue
        if not bool(torch.isfinite(boxes).all().item()):
            raise ValueError("Ignore boxes must be finite")
        x1, y1, x2, y2 = boxes.unbind(1)
        if not bool(((x2 > x1) & (y2 > y1)).all().item()):
            raise ValueError("Ignore boxes must have positive width and height")
        inside = (
            (cx[0].unsqueeze(0) > x1.unsqueeze(1))
            & (cx[0].unsqueeze(0) < x2.unsqueeze(1))
            & (cy[0].unsqueeze(0) > y1.unsqueeze(1))
            & (cy[0].unsqueeze(0) < y2.unsqueeze(1))
        )
        mask[batch_index] = inside.any(dim=0)
    return mask


class _IgnoreMaskedBCE(torch.nn.Module if torch is not None else object):
    """Zero only negative objectness BCE entries at ignored anchor centres."""

    def __init__(self, criterion, ignore_mask):
        if torch is not None:
            super().__init__()
        self.criterion = criterion
        self.ignore_mask = ignore_mask

    def forward(self, inputs, targets):
        losses = self.criterion(inputs, targets)
        # YOLOX objectness is [B*A, 1]; foreground classification is [Nfg, C].
        if inputs.ndim == 2 and inputs.shape[1] == 1 and inputs.shape[0] == self.ignore_mask.numel():
            ignored_negative = self.ignore_mask.reshape(-1, 1) & targets.eq(0)
            losses = losses.masked_fill(ignored_negative, 0.0)
        return losses


if _YOLOXHead is not None:
    class IgnoreAwareYOLOXHead(_YOLOXHead):
        """Pinned YOLOXHead with ignored regions excluded from negative obj loss."""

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
                return super().get_losses(
                    imgs, x_shifts, y_shifts, expanded_strides,
                    labels, outputs, origin_preds, dtype,
                )
            if len(boxes) != outputs.shape[0]:
                raise ValueError("One ignore-box collection is required per batch image")
            mask = build_anchor_ignore_mask(x_shifts, y_shifts, expanded_strides, boxes)
            original = self.bcewithlog_loss
            self.bcewithlog_loss = _IgnoreMaskedBCE(original, mask)
            try:
                return super().get_losses(
                    imgs, x_shifts, y_shifts, expanded_strides,
                    labels, outputs, origin_preds, dtype,
                )
            finally:
                self.bcewithlog_loss = original
                self.clear_ignore_boxes()
else:
    class IgnoreAwareYOLOXHead:  # pragma: no cover
        def __init__(self, *args, **kwargs):
            raise RuntimeError(
                "Clone YOLOX at pinned commit " + YOLOX_SOURCE_COMMIT
            )


def attach_ignore_aware_yolox_s_head(model, exp):
    """Replace the 4-class YOLOX-S head after setting exp.num_classes=4."""
    if _YOLOXHead is None:
        raise RuntimeError("YOLOX is unavailable; use commit " + YOLOX_SOURCE_COMMIT)
    original = getattr(model, "head", None)
    if not isinstance(original, _YOLOXHead):
        raise TypeError("model.head must be the pinned YOLOXHead")
    if int(exp.num_classes) != 4 or int(original.num_classes) != 4:
        raise ValueError("Set exp.num_classes=4 before exp.get_model()")
    model.head = IgnoreAwareYOLOXHead(
        num_classes=4, width=float(exp.width), strides=list(original.strides),
        in_channels=[256, 512, 1024], act="silu", depthwise=False,
    )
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


def run_backward_smoke(model, dataset, device="cpu", batch_size=2):
    """Run one real-data forward/loss/backward smoke; no optimizer step."""
    if torch is None:
        raise RuntimeError("PyTorch is required")
    if batch_size < 2 or len(dataset) < batch_size:
        raise ValueError("batch_size must be at least two and fit the selected split")
    positive = ignored = None
    cached = {}
    for index in range(min(len(dataset), 512)):
        sample = dataset[index]
        cached[index] = sample
        if positive is None and len(sample["targets"]):
            positive = sample
        if ignored is None and len(sample["ignore_boxes"]):
            ignored = sample
        if positive is not None and ignored is not None:
            break
    if positive is None or ignored is None:
        raise ValueError("Could not find both a positive and ignored-region sample")
    samples = [positive]
    if ignored is not positive:
        samples.append(ignored)
    for index in range(min(len(dataset), 512)):
        if len(samples) >= batch_size:
            break
        sample = cached.get(index) or dataset[index]
        if all(sample["image_id"] != item["image_id"] for item in samples):
            samples.append(sample)
    if len(samples) < batch_size:
        raise ValueError("Could not collect enough distinct smoke-test samples")
    samples = samples[:batch_size]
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
        "status": "PASS",
        "batch_size": int(images.shape[0]),
        "image_tensor_shape": list(images.shape),
        "target_tensor_shape": list(targets.shape),
        "image_ids": [s["image_id"] for s in samples],
        "target_object_counts": [len(s["targets"]) for s in samples],
        "ignored_box_counts": [len(s["ignore_boxes"]) for s in samples],
        "loss_components": [
            float(v.detach().cpu()) if hasattr(v, "detach") else float(v)
            for v in losses[:5]
        ],
        "foreground_ratio": float(losses[5]),
        "gradient_tensors": len(grads),
        "optimizer_steps": 0,
        "parameter_updates": False,
        "checkpoint_downloaded": False,
        "training_performed": False,
    }
    model.zero_grad(set_to_none=True)
    return report
