> **Active dataset update — 2026-12-03:** MIO-TCD Localization is the active dataset. The BDD100K-specific class mapping, data-conversion assumptions and evaluation split described in the earlier research below are historical and must not be reused. YOLOX-S is a candidate only; its compatibility, exact checkpoint provenance and licensing must be revalidated against MIO-TCD before training. No MIO-TCD model training or evaluation has been completed.

# P5 — Model Baseline

| Field | Value |
|---|---|
| Project | Intelligent Traffic Monitoring System |
| Phase | P5 — Dataset Research and Model Baseline |
| Status | YOLOX-S candidate technically smoke-tested on Colab; no training/evaluation; pretrained checkpoint weight license unresolved |
| Active dataset | MIO-TCD Localization |
| Execution environment | Google Colab |

## 1. Candidate status

YOLOX-S (PyTorch) remains a candidate from earlier research, not a confirmed MIO-TCD baseline. Before adopting it, validate the dataset converter, class ordering, training code/runtime compatibility, pretrained checkpoint source and applicable licenses.

The earlier comparison considered YOLOX-S, RT-DETRv2-R18 and the Ultralytics YOLO family. Those comparisons were not benchmarked on MIO-TCD and do not establish a winner for this dataset.

## 2. Required model verification

1. Verify the exact repository and package version to be used.
2. Review the repository license separately from checkpoint and pretrained-data terms.
3. Record the exact checkpoint source, filename, version and checksum.
4. Confirm that the selected model accepts the converted MIO-TCD annotation format.
5. Verify class ID ordering against the approved source-to-project mapping.
6. Inspect the Colab GPU model, VRAM, RAM, Python, PyTorch and CUDA versions.
7. Run a one-batch forward/loss/backward smoke test.
8. Record measured memory and execution time before approving a full run.

Official candidate references:
- YOLOX: https://github.com/Megvii-BaseDetection/YOLOX
- YOLOX custom-data guide: https://github.com/Megvii-BaseDetection/YOLOX/blob/main/docs/train_custom_data.md
- RT-DETR: https://github.com/lyuwenyu/RT-DETR
- Ultralytics licensing: https://www.ultralytics.com/license

These links are research references, not confirmation that a particular package/checkpoint is approved for this project.

## 3. Evaluation protocol

After a valid dataset split and training pipeline exist, report:
- Precision and recall.
- mAP@0.5 and mAP@0.5:0.95.
- Per-class AP for car, motorcycle, bus and truck.
- Confusion matrix and representative false-positive/false-negative cases.
- Detector-only latency and throughput with hardware/runtime conditions.

Tracking metrics (HOTA, IDF1, MOTA), counting error and congestion classification belong to later evaluation tasks and require suitable ground truth. Do not report them from image-level detection validation.

## 4. Baseline acceptance gates

- [ ] MIO-TCD license/usage terms reviewed.
- [ ] Source class taxonomy and project mapping approved.
- [ ] Annotation conversion tests and visual checks pass.
- [ ] Fixed train/validation/evaluation manifests are reviewed.
- [ ] Candidate package and checkpoint terms are recorded.
- [ ] Colab environment and GPU resources are measured.
- [ ] One-batch smoke test succeeds.
- [ ] Pilot results are reviewed before full training.

No accuracy target is predeclared. Establish one after a reproducible pilot.

## 5. Historical notes

Earlier versions of this document selected YOLOX-S for BDD100K and described BDD100K-specific split and tracking methodology. Those assumptions are superseded for the active dataset. Retain the earlier Git history for traceability; consult the current MIO-TCD research and readiness documents for active decisions.

**Current status:** No MIO-TCD model training, detector benchmark or evaluation has been performed.


## 6. Notebook 06 implementation snapshot — 2026-12-06

PR #23 containing `notebooks/colab/06_yolox_detector_smoke_test.ipynb` was merged, but Z.ai's independent audit found a deterministic `NameError` before model initialization. Corrective PR #24 is pending review. The notebook has **not** been executed in Colab; do not run it until the correction is merged.

- YOLOX source is pinned to commit `e1052df71842031413f6030723c3607b839c80ce` (release `0.1.1rc0`); the notebook records hashes of key upstream source files.
- The original YOLOX-S COCO experiment is 80-class. The project four-class mapping is verified from the canonical config, but the detector head is not silently changed.
- Colab's installed torch/torchvision pair is preserved and recorded; helper import dependencies are pinned. Compatibility is determined by the runtime checks and synthetic forward, not by a claim made before execution.
- The official model zoo's standard YOLOX-S entry links to the [YOLOX 0.1.1rc0 release asset](https://github.com/Megvii-BaseDetection/YOLOX/releases/download/0.1.1rc0/yolox_s.pth) (72,089,125 bytes). GitHub release metadata has no asset digest, and separate pretrained-weight license/redistribution terms were not clear in the reviewed official model-zoo/release material. No checkpoint is downloaded or loaded. The YOLOX source-code Apache-2.0 license is not treated as a weight license. The older storage 0.0.1 checkpoint is legacy; the 0.1.1rc0 release notes warn that old weights are incompatible with updated normalization unless legacy mode is enabled.
- The optional labelled filename-membership audit is disabled by default. Real labelled batch, loss/backward and training remain blocked; no images are read by the default path.

This implementation does not approve training, create splits, or establish model accuracy/performance. Notebook 07 remains a separate approval.


## 7. Notebook 06 final verification — 2026-12-08

Notebook 06 is **COMPLETED / CLOSED (PASS)** for its defined smoke-test scope. The fresh Colab run passed runtime/dependency checks, pinned YOLOX source provenance, YOLOX-S architecture initialization and synthetic forward validation. The model initialized as the original 80-class COCO experiment (8,968,255 parameters); the project mapping remains the canonical four-class mapping and the head was not adapted in Notebook 06. Synthetic input shape was 1×3×640×640 and output shape was (1, 8400, 85), with all shape/finite/repeatability assertions passing.

The membership audit independently verified exact filename-set equality for 110,000 labelled IDs and 110,000 expected training files. It did not read image bytes or create split manifests.

**Checkpoint gate remains BLOCKED.** The official YOLOX-S `yolox_s.pth` asset was not downloaded or loaded because its separate pretrained-weight license/redistribution terms remain unclear. The Apache-2.0 source-code license is not treated as a checkpoint license. Notebook 07 planning must include a compliant alternative if this remains unresolved (for example, a separately verified licensed checkpoint or a training-from-scratch feasibility assessment). No MIO-TCD training, detector accuracy benchmark or evaluation has been performed.
