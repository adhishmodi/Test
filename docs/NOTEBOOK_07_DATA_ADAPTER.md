# PR #30 — MIO-TCD YOLOX adapter

**Pinned upstream:** [YOLOX commit e1052df](https://github.com/Megvii-BaseDetection/YOLOX/tree/e1052df71842031413f6030723c3607b839c80ce).  
**Scope:** dataset adapter and ignored-source-class loss masking. No training, checkpoint download, evaluation, or deployment is included.

## Data contract

The adapter reads the original six-column `gt_train.csv`, the accepted Notebook 04 `image_split_manifest.csv`, and `configs/data/mio_tcd_class_mapping.json`. It uses the canonical IDs car=0, motorcycle=1, bus=2, truck=3 and fails on unknown classes, unsafe/duplicate manifest paths, missing annotation rows, and source/manifest count mismatches.

At the pinned YOLOX revision, the training target tensor is `[batch, max_labels, 5]` with rows `[class_id, center_x, center_y, width, height]` in resized-image pixels. The adapter uses YOLOX-style top-left resize/padding, OpenCV INTER_LINEAR, BGR-to-RGB conversion and ImageNet normalization. Images with no mapped target objects remain valid samples with empty target rows.

## Ignored source annotations

The mapping's null classes (motorized_vehicle, pedestrian, bicycle and non-motorized_vehicle) are retained as separate XYXY ignore boxes. They are not silently converted to background.

The pinned `YOLOXHead.get_losses` applies unreduced objectness BCE to every anchor, while classification and IoU regression are applied to foreground anchors. `IgnoreAwareYOLOXHead` uses the upstream anchor-centre formula `(grid_shift + 0.5) * stride` and zeros only negative objectness BCE entries whose centres lie strictly inside ignored boxes.

Positive objectness targets remain active even when their anchors overlap ignored regions. Foreground classification and regression remain unchanged. The wrapper is installed for one loss calculation and restored in a `finally` block; per-batch ignore boxes are cleared afterward.

This is an anchor-centre mask, not an IoU/fractional-overlap mask. Real-batch Colab validation is still required before training.

## Augmentation boundary

The adapter intentionally performs deterministic resize/padding only. Do not enable Mosaic, MixUp, random perspective, crops or flips until those transforms update ignored boxes and target boxes together. That work belongs in the later training workflow.

## Colab real-batch backward smoke

Clone the exact source revision:

```bash
git clone https://github.com/Megvii-BaseDetection/YOLOX.git
cd YOLOX
git checkout e1052df71842031413f6030723c3607b839c80ce
```

Then, after the dataset and manifest are available:

```python
import torch
from yolox.exp import get_exp
from ml.data.mio_tcd.yolox_adapter import MioTCDYOLOXDataset
from ml.data.mio_tcd.yolox_ignore import attach_ignore_aware_yolox_s_head, run_backward_smoke

dataset = MioTCDYOLOXDataset(
    dataset_root="/content/MIO-TCD-Localization",
    annotation_csv="/content/MIO-TCD-Localization/gt_train.csv",
    split_manifest_csv="/content/split_outputs/image_split_manifest.csv",
    mapping_config="configs/data/mio_tcd_class_mapping.json",
    split="train",
)
exp = get_exp(None, "yolox-s")
exp.num_classes = 4
model = attach_ignore_aware_yolox_s_head(exp.get_model(), exp)
device = "cuda:0" if torch.cuda.is_available() else "cpu"
print(run_backward_smoke(model, dataset, device=device, batch_size=2))
```

The helper selects a small real batch containing a positive target and ignored region, runs forward/loss/backward, and checks finite losses and gradients. It performs zero optimizer steps, changes no parameters, downloads no checkpoint, and is not model training. Execute only after owner approval.

## Verification status

- Fixture tests cover class mapping, truck aggregation, pixel-space geometry, ignored boxes, empty-target images, invalid-row reconciliation, path safety, anchor-centre masking, positive-objectness preservation and ignored-negative gradients.
- PyTorch-dependent loss tests run when PyTorch is installed; they are skipped in lightweight CI if it is absent.
- The actual pinned YOLOX integration/backward smoke remains **not executed** until Colab validation.
- Checkpoint licensing remains blocked; this PR does not download or use weights.

No tracking, counting, density, congestion, accuracy, FPS or real-time claim is made.


## PR #30 remediation notes

- **D1:** Dedicated CPU PyTorch + pinned YOLOX CI job ensures tensor-dependent tests execute rather than skip.
- **D2:** Fail-closed interception verifies the pinned YOLOX objectness BCE and four-class classification BCE calls both occur exactly once; only negative objectness entries are masked. The original criterion and temporary ignore state are restored in `finally`.
- **D3:** Replacement-head channels, width, activation and depthwise mode are derived from the actual model/experiment and validated against stem/stride metadata; a YOLOX-S parameter-count regression test is included.
- **D4:** Notebook 04 audit and adapter share row-invalidity rules. Adapter reconciliation counts all invalid rows, including ignored-source-class rows.
- **S1–S4:** Added tests for multi-level anchor grids, strict box boundaries, tiny boxes, downscaled target/ignore geometry and deterministic positive/ignored smoke-sample selection.

Pinned YOLOX integration CI uses synthetic tensors only. It does not run the real dataset batch, download checkpoints, update parameters or train. The owner-approved Colab real-batch backward smoke remains separate.


### CI verification

On 2026-12-11, the PR #30 remediation workflow completed successfully against code head `a84549117f64449f7f82184fb5edfa24bb05eadf`:

- Lightweight job: passed.
- CPU integration job: **36 tests passed, zero skipped**.
- Integration environment: PyTorch 2.6.0 CPU and YOLOX source commit `e1052df71842031413f6030723c3607b839c80ce`.
- The integration tests exercise the actual pinned YOLOX head/loss path with synthetic tensors and deterministic geometry. They do not use the MIO-TCD real dataset batch, download a checkpoint, perform optimizer updates or train.
