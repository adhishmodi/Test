# P5 — Training Plan

| Field | Value |
|---|---|
| Project | Intelligent Traffic Monitoring System |
| Phase | P5 — Dataset Research and Model Baseline |
| Status | Notebooks 01–06 executed/reviewed; Notebook 06 completed and closed PASS on 2026-12-08. Exact 110,000-ID membership audit passed. Checkpoint weight license remains unresolved; no training or split manifests created |
| Active dataset | MIO-TCD Localization |
| Dataset host | Kaggle |
| Execution environment | Google Colab |
| Code and documentation | GitHub: adhishmodi/Test |
| Initial detector baseline | YOLOX-S source pinned; Notebook 06 Colab environment/synthetic smoke test passed; separate checkpoint-weight license remains blocked pending clarification |

## 1. Current execution workflow

1. Keep the dataset on [Kaggle](https://www.kaggle.com/datasets/jimenavargasvega/mio-tcd-localization-para-entrenar).
2. Open the GitHub notebook in Google Colab using its badge.
3. Add KAGGLE_USERNAME and KAGGLE_KEY to Colab Secrets. Never place credentials in notebook source or outputs.
4. Download the dataset into temporary /content storage. Do not copy the dataset to GitHub or require Google Drive.
5. Execute Notebook 01 and review its report and annotation preview. **Completed 2026-12-03.**
6. Execute Notebook 02 and review the full source inventory and annotation/image audit. **Completed; output reviewed 2026-12-05.**
7. Execute corrected Notebook 03 and review mapping, conversion, portable paths and row accounting. **Completed; latest output with final guard assertions reviewed 2026-12-05.**
8. Execute Notebook 04's source metadata review. **Executed; output ZIP reviewed 2026-12-05 and independently rechecked by Z.ai on 2026-12-06.** No grouping-column candidates or README grouping mentions were found; README references to the predefined train/test pools and submission files triggered the safe block. The reviewed files indicate that `gt_train.csv` supplies labels for the 110,000-image training pool (351,549 annotation rows), while the 27,743-image test pool has no public ground truth in the inspected package. `your_result_train.csv` (220,360 rows) and `your_result_test.csv` (55,529 rows) are prediction-format templates, not labels. No manifests were generated. The exact mapping of all 110,000 labelled IDs to files in the expected training directory remains to be formally verified.
9. Execute Notebook 05 visual QA independently on the labelled `gt_train.csv` pool. **Executed; output ZIP and visual evidence independently reviewed by Z.ai on 2026-12-06.** The reviewed report contains 12 sampled images, 33 target objects across all four target classes, and a maximum XYXY↔XYWH round-trip reconstruction error of approximately 1.1e-13 pixels. The sample QA passed; it is not a full manual review of every image.
10. **Notebook 06 completed 2026-12-08.** PRs #23, #24 and #25 are merged. Fresh Colab run passed runtime/dependencies/source provenance/YOLOX-S architecture/synthetic forward. Exact membership audit passed: 110,000 unique labelled IDs matched 110,000 expected training files, with zero missing/unexpected/duplicate/case-collision stems. Z.ai independently reviewed the ZIP and all 18 checksum entries passed. Checkpoint download/load remains BLOCKED pending separate weight-license clarification. No real batch, training, parameter updates or split-manifest generation occurred.
11. Run baseline training/evaluation in Notebook 07 only after a separate approved implementation batch and successful data/model/license gates.

Colab runtimes are temporary. After a reset, download the dataset again. GPU availability and session limits vary; dataset validation and preprocessing do not inherently require a GPU.

## 2. Notebook sequence and status

| Notebook | Purpose | Status |
|---|---|---|
| [01 — Dataset validation](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/01_mio_tcd_dataset_validation.ipynb) | Initial source inspection, annotation counts, image references, sampled checks and visual preview | Executed; output reviewed |
| [02 — Source inventory and full audit](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/02_mio_tcd_annotation_preprocessing.ipynb) | Full annotation/image resolution, decode, dimensions, bounds, duplicate and invalid-row audit | Executed; full output reviewed 2026-12-05 |
| [03 — Class mapping and conversion](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/03_mio_tcd_class_mapping_conversion.ipynb) | Apply canonical mapping config; convert valid mapped annotations to normalized xywh; export diagnostics | Corrected; final guard additions executed and latest output reviewed 2026-12-05 |
| [04 — Metadata review and deterministic split manifests](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/04_mio_tcd_split_manifests.ipynb) | Inspect source metadata and official split references before any internal split | Executed; output reviewed 2026-12-05 and independently rechecked 2026-12-06; no manifests; exact split semantics and image membership unresolved |
| [05 — Visual QA and export](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/05_mio_tcd_visual_qa.ipynb) | Compare source XYXY boxes with normalized XYWH round-trip overlays on deterministic class-balanced samples | Executed; output and visual evidence reviewed 2026-12-06; split-independent; sampled QA passed |
| [06 — Detector environment and YOLOX-S smoke test](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/06_yolox_detector_smoke_test.ipynb) | Runtime, source, architecture, synthetic inference, checkpoint gate and exact membership audit | **COMPLETED / CLOSED — PASS (2026-12-08).** Checkpoint weights remain blocked; no real batch/training. |
| 07 — Baseline training and evaluation | Train and evaluate a reproducible baseline, export measured artifacts | Not authorized; separate approval required |

Detailed Notebook 06 design and chronological implementation history are in [docs/NOTEBOOK_06_DETECTOR_SMOKE_TEST_PLAN.md](docs/NOTEBOOK_06_DETECTOR_SMOKE_TEST_PLAN.md); the authoritative closure evidence is summarized in [docs/NOTEBOOK_06_EXECUTION_RECONCILIATION.md](docs/NOTEBOOK_06_EXECUTION_RECONCILIATION.md). Notebook 07 follow-up work packages are outlined in [docs/NOTEBOOK_07_FOLLOWUP_PR_BRIEFS.md](docs/NOTEBOOK_07_FOLLOWUP_PR_BRIEFS.md).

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
- Do not create split manifests or decide the split strategy as part of Notebook 06.

## 6. Model baseline — pending revalidation

YOLOX-S is the approved initial baseline direction, not permission to begin training. Before baseline training:
- Verify the exact repository and package version.
- Verify pretrained checkpoint source, checksum and separate license terms.
- Confirm architecture/checkpoint compatibility and the four-class head strategy.
- Inspect Colab GPU model, VRAM, RAM, Python, PyTorch and CUDA versions.
- Complete Notebook 06 synthetic smoke tests and, only after the data gate, the optional tiny-batch test.
- Obtain separate owner approval for Notebook 07 training.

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

## 9. Current status and next action

**Current status:** Notebook 06 is completed and closed PASS (2026-12-08); PRs #23, #24 and #25 are merged. The fresh Colab synthetic smoke test and exact 110,000-ID filename membership audit passed, with Z.ai review reported PASS. The membership audit read zero image bytes and created no manifests. The official YOLOX-S checkpoint remains blocked by unresolved separate weight-license terms; no checkpoint was downloaded. No real labelled batch, training, optimizer update or split-manifest generation occurred. See [Notebook 06 execution reconciliation](docs/NOTEBOOK_06_EXECUTION_RECONCILIATION.md). **Next action:** complete the separately approved Notebook 07 prerequisites and obtain owner approval before split generation, adapter implementation, checkpoint acquisition or training.


## Notebook 06 final disposition — 2026-12-08

Notebook 06 is closed. Its successful scope is environment/dependency verification, pinned YOLOX source provenance, architecture initialization, synthetic inference and exact labelled-image filename membership. The checkpoint and real-data batch gates remain blocked/not run, respectively; this does not invalidate the completed smoke-test scope. The 27,743-image official test pool remains untouched. No split manifests have been generated. Notebook 07 planning may proceed, but training implementation/execution requires separate owner approval and a checkpoint strategy that respects the unresolved weight-license gate.

### Selected internal split policy for Notebook 07 planning

- Train / validation / internal test: 80% / 10% / 10% (88,000 / 11,000 / 11,000 images, based on the 110,000-image labelled pool).
- Split at image level using deterministic multi-label stratification by presence of car, motorcycle, bus and truck; preserve negative images.
- Seed: 42.
- Keep the separate 27,743-image official test pool untouched; it has no public ground truth in the inspected package.
- If camera/sequence/temporal grouping metadata is discovered before manifest generation, prefer group-aware splitting to reduce leakage risk.
- This is an internal project policy, not an official MIO-TCD benchmark split. Do not generate manifests until the implementation is separately approved. Reconcile `configs/data/mio_tcd_split_policy.json` with this selected policy as part of that approved implementation; the existing config must not silently override this decision.
