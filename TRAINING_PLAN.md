# P5 — Training Plan

| Field | Value |
|---|---|
| Project | Intelligent Traffic Monitoring System |
| Phase | P5 — Dataset Research and Model Baseline |
| Status | Notebooks 01–05 executed/reviewed; Notebook 04 manifest generation remains blocked pending official split-semantics and image-membership resolution |
| Active dataset | MIO-TCD Localization |
| Dataset host | Kaggle |
| Execution environment | Google Colab |
| Code and documentation | GitHub: adhishmodi/Test |
| Initial detector baseline | YOLOX-S; compatibility and license checks pending |

## 1. Current execution workflow

1. Keep the dataset on [Kaggle](https://www.kaggle.com/datasets/jimenavargasvega/mio-tcd-localization-para-entrenar).
2. Open the GitHub notebook in Google Colab using its badge.
3. Add KAGGLE_USERNAME and KAGGLE_KEY to Colab Secrets. Never place credentials in notebook source or outputs.
4. Download the dataset into temporary /content storage. Do not copy the dataset to GitHub or require Google Drive.
5. Execute Notebook 01 and review its report and annotation preview. **Completed 2026-12-03.**
6. Execute Notebook 02 and review the full source inventory and annotation/image audit. **Completed; output reviewed 2026-12-05.**
7. Execute corrected Notebook 03 and review mapping, conversion, portable paths and row accounting. **Completed; latest output with final guard assertions reviewed 2026-12-05.**
8. Execute Notebook 04's source metadata review. **Executed; output ZIP reviewed 2026-12-05 and independently rechecked by Z.ai on 2026-12-06.** No grouping-column candidates or README grouping mentions were found; README references to the predefined train/test pools and submission files triggered the safe block. The reviewed files indicate that `gt_train.csv` supplies labels for the 110,000-image training pool (351,549 annotation rows), while the 27,743-image test pool has no public ground truth in the inspected package. `your_result_train.csv` (220,360 rows) and `your_result_test.csv` (55,529 rows) are prediction-format templates, not labels. No manifests were generated. Notebook 04's blocker explanation is corrected in this PR; rerun it after merge.
9. Execute Notebook 05 visual QA independently on the labelled `gt_train.csv` pool. **Executed; output ZIP and visual evidence independently reviewed by Z.ai on 2026-12-06.** The reviewed report contains 12 sampled images, 33 target objects across all four target classes, and a maximum XYXY↔XYWH round-trip reconstruction error of approximately 1.1e-13 pixels. The sample QA passed; it is not a full manual review of every image.
10. Revalidate the detector environment and perform a one-batch smoke test in Notebook 06 only after data gates pass.
11. Run baseline training/evaluation in Notebook 07 only after a separate approved implementation batch.

Colab runtimes are temporary. After a reset, download the dataset again. GPU availability and session limits vary; dataset validation and preprocessing do not inherently require a GPU.

## 2. Notebook sequence and status

| Notebook | Purpose | Status |
|---|---|---|
| [01 — Dataset validation](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/01_mio_tcd_dataset_validation.ipynb) | Initial source inspection, annotation counts, image references, sampled checks and visual preview | Executed; output reviewed |
| [02 — Source inventory and full audit](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/02_mio_tcd_annotation_preprocessing.ipynb) | Full annotation/image resolution, decode, dimensions, bounds, duplicate and invalid-row audit | Executed; full output reviewed 2026-12-05 |
| [03 — Class mapping and conversion](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/03_mio_tcd_class_mapping_conversion.ipynb) | Apply canonical mapping config; convert valid mapped annotations to normalized xywh; export diagnostics | Corrected; final guard additions executed and latest output reviewed 2026-12-05 |
| [04 — Metadata review and deterministic split manifests](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/04_mio_tcd_split_manifests.ipynb) | Inspect source metadata and official split references before any internal split | Executed; output reviewed 2026-12-05 and independently rechecked 2026-12-06; blocked pending official split-semantics and image-membership resolution; rerun after this correction PR is merged |
| [05 — Visual QA and export](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/05_mio_tcd_visual_qa.ipynb) | Compare source XYXY boxes with normalized XYWH round-trip overlays on deterministic class-balanced samples | Executed; output and visual evidence reviewed 2026-12-06; split-independent; sampled QA passed |
| 06 — Detector environment and smoke test | Verify YOLOX-S package/checkpoint/license and run one-batch forward/loss/backward | Blocked on data gates and separate approval |
| 07 — Baseline training and evaluation | Train and evaluate a reproducible baseline, export measured artifacts | Blocked on data/model gates and separate approval |

Before any future notebook is created, inspect this plan, notebooks/README.md, the active phase plan, adjacent notebooks, source metadata and supporting utilities/tests. Define its purpose and prerequisites in documentation first.

## 3. P5.2 validation evidence

The owner-provided Notebook 01 output recorded:
- 351,549 annotation rows and 110,000 unique annotated image IDs.
- 137,743 image files discovered.
- 0 missing/ambiguous annotated image IDs.
- 5 zero-area boxes.
- 1,000 sampled images with 0 reported decode/dimension issues.
- 12 annotated preview images.
- 11 source classes.

This was a sample-based first validation, not a full-corpus coordinate-bounds audit.

## 4. P5.3 — annotation preprocessing

The detailed scope and acceptance criteria are in [P5_3_ANNOTATION_PREPROCESSING_PLAN.md](P5_3_ANNOTATION_PREPROCESSING_PLAN.md).

P5.3 comprises:
1. Source inventory and schema contract.
2. Full annotation/image integrity audit.
3. Approved four-class mapping.
4. Detector-neutral normalized xywh conversion with explicit invalid/ignored accounting.
5. Deterministic split manifests after source metadata inspection.
6. Visual QA and export.

P5.3 does not train a detector, select a final model, benchmark mAP, implement tracking or deploy the application.

## 5. Data conversion and split rules

- Load the canonical mapping from configs/data/mio_tcd_class_mapping.json. Never duplicate the mapping in notebook code.
- Target IDs are car=0, motorcycle=1, bus=2, truck=3.
- Work vans map to truck; generic motorized_vehicle, pedestrian, non-motorized_vehicle and bicycle are explicitly ignored.
- Keep image IDs as source strings and image paths relative to the dataset root.
- Account for each source annotation as converted, rejected or ignored.
- Do not silently clip or repair invalid boxes.
- The internal 80/10/10 policy is not an official benchmark split.
- Inspect camera/sequence/temporal metadata before selecting image-level versus group-aware splitting.

## 6. Model baseline — pending revalidation

YOLOX-S is the approved initial baseline direction, not permission to begin training. Before the smoke test:
- Verify the exact repository and package version.
- Verify pretrained checkpoint source, checksum and separate license terms.
- Confirm annotation conversion and class ordering.
- Inspect Colab GPU model, VRAM, RAM, Python, PyTorch and CUDA versions.
- Run a one-batch forward/loss/backward smoke test.
- Record measured memory and execution time.

Do not reuse an old BDD100K recipe without revalidating the dataset and labels.

## 7. Experiment outputs

The existing experiment exporter in kaggle/experiment_logger.py and kaggle/sync_results.py was originally written for Kaggle execution. Adapt and test its runtime integration before using it from Colab.

For completed training runs, retain curated artifacts such as metrics.json, training_history.csv, classification_report.txt, confusion_matrix.png, training_curves.png, predictions.csv, training.log and sync_manifest.json.

Never fabricate metrics or predictions. The object-level confusion matrix/report is diagnostic and does not replace detector AP/mAP. Never upload datasets, raw media, weights, checkpoints, credentials or caches to GitHub.

## 8. Notebook 02 and Notebook 03 execution evidence (2026-12-05)

Notebook 02 full-corpus audit:
- 351,549 source annotation rows; 110,000 unique annotated image IDs; 137,743 image files discovered.
- 110,000/110,000 annotated image IDs resolved uniquely; zero unresolved IDs and zero image decode errors.
- 351,544 valid rows and five invalid rows, all reason-coded as zero_or_negative_area.
- No duplicate annotation rows in the supplied audit CSV.

Notebook 03 conversion:
- 313,961 target annotations converted across 107,859 unique images.
- 5 mapped target annotations rejected; 37,583 source rows explicitly ignored.
- Exact accounting: 313,961 + 5 + 37,583 = 351,549 source rows.
- Target counts: car 233,494; motorcycle 1,837; bus 10,598; truck 68,032.
- All 11 source labels are represented; work_van contributes 8,709 truck annotations.
- Image paths are dataset-relative POSIX paths; no absolute paths or backslashes were found.
- All normalized values inspected were finite and within [0,1].
- Mapping version 1.0.0 and SHA-256 checksums are recorded in preprocessing_summary.json.

These results apply to the supplied dataset snapshot. Keep full derived labels and ZIPs private.

## 9. Current status

**Next action:** after this correction PR is merged, rerun Notebook 04 and share its corrected output ZIP for review. In parallel, investigate official split membership and label availability. Do not begin detector training or create internal manifests until the split policy is explicitly approved.
