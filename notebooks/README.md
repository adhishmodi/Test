# Colab notebooks

All notebooks in this directory are designed to open directly from GitHub in Google Colab. Each notebook must include a Colab badge pointing to its GitHub main-branch path.

## Approved notebook sequence

| Notebook | Purpose | Status |
|---|---|---|
| [01 — MIO-TCD dataset validation](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/01_mio_tcd_dataset_validation.ipynb) | Initial source inspection, class counts, image references, sampled checks and visual preview | Executed; output reviewed 2026-12-03 |
| [02 — MIO-TCD source inventory and full audit](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/02_mio_tcd_annotation_preprocessing.ipynb) | Full annotation/image resolution, decode, dimensions, bounds, duplicate and invalid-row audit | Executed; output reviewed 2026-12-05 |
| [03 — Class mapping and annotation conversion](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/03_mio_tcd_class_mapping_conversion.ipynb) | Apply canonical mapping config and convert valid mapped boxes to normalized XYWH | Corrected; final guard additions executed and latest output reviewed 2026-12-05 |
| [04 — Approved multi-label split manifests](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/04_mio_tcd_split_manifests.ipynb) | Recheck grouping metadata and generate deterministic 80/10/10 internal manifests | PR #29 implementation added; Colab execution and output review pending |
| [05 — Visual QA and export](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/05_mio_tcd_visual_qa.ipynb) | Compare source pixel XYXY boxes with normalized XYWH round-trip overlays on a deterministic class-balanced sample | Executed; output and visual evidence reviewed 2026-12-06; split-independent; sampled QA passed |
| [06 — Detector environment and YOLOX-S smoke test](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/06_yolox_detector_smoke_test.ipynb) | Runtime inventory, pinned YOLOX source, architecture initialization, synthetic forward checks, checkpoint/license gate and exact labelled-image membership audit | **COMPLETED / CLOSED — PASS.** Fresh Colab run and Z.ai review passed 2026-12-08; 110,000/110,000 labelled IDs matched. Checkpoint weights remain blocked; no real batch or training performed. |
| 07 — Baseline training and evaluation | Train/evaluate the approved detector baseline and export measured artifacts | Not authorized; separate approval required |

**Notebook 06 implementation:** [06_yolox_detector_smoke_test.ipynb](colab/06_yolox_detector_smoke_test.ipynb)  
**Notebook 06 detailed plan:** [docs/NOTEBOOK_06_DETECTOR_SMOKE_TEST_PLAN.md](../docs/NOTEBOOK_06_DETECTOR_SMOKE_TEST_PLAN.md)  
**Notebook 06 execution reconciliation:** [docs/NOTEBOOK_06_EXECUTION_RECONCILIATION.md](../docs/NOTEBOOK_06_EXECUTION_RECONCILIATION.md)  
**Notebook 07 follow-up PR briefs:** [docs/NOTEBOOK_07_FOLLOWUP_PR_BRIEFS.md](../docs/NOTEBOOK_07_FOLLOWUP_PR_BRIEFS.md)  
**PR #29 split implementation:** [docs/NOTEBOOK_07_SPLIT_MANIFEST_IMPLEMENTATION.md](../docs/NOTEBOOK_07_SPLIT_MANIFEST_IMPLEMENTATION.md)

Detector environment verification and baseline training are later steps documented in TRAINING_PLAN.md. They are not part of P5.3.

## Notebook creation gate

Before creating or renumbering a notebook, inspect README.md, this index, TRAINING_PLAN.md, the active phase plan, adjacent notebooks, source metadata, configuration files, utilities and tests. Document the new notebook's purpose, prerequisites, inputs, outputs, execution order and acceptance criteria first. Do not create a notebook just because its number is next.

## Execution workflow

- Kaggle is the dataset host.
- Google Colab is the notebook execution environment.
- GitHub stores notebook source, utilities, tests and documentation.
- Do not commit datasets, raw media, credentials, full derived labels, weights or checkpoints.
- Colab runtime files are temporary unless copied to approved private storage.
- Every new Colab notebook must include this badge pattern, updated to its exact GitHub path:

```markdown
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/adhishmodi/Test/blob/main/path/to/notebook.ipynb)
```

## Reviewed execution evidence — 2026-12-05 / 2026-12-06

- Notebook 02: 351,549 source rows audited; 110,000 annotated IDs resolved; zero decode errors; five zero-area invalid rows.
- Notebook 03: 313,961 target boxes converted; five mapped rows rejected; 37,583 rows explicitly ignored; 351,549 total source rows accounted for.
- Notebook 03 includes the canonical work_van → truck mapping and dataset-relative POSIX image paths. The latest run also passed the final path, normalized-range and complete-class-coverage assertions.
- Full output archives remain owner-held/private; they are not committed to GitHub.

Notebook 04's original output ZIP was reviewed on 2026-12-05 and independently rechecked by Z.ai on 2026-12-06. It found no grouping-column candidates or README grouping mentions. README references to predefined pools and submission files were resolved through the later Notebook 06 evidence reconciliation: `gt_train.csv` labels the 110,000-image training pool, while the separate 27,743-image test pool has no public ground truth in the inspected package; `your_result_*.csv` are prediction templates, not labels. Notebook 06 then verified exact membership of 110,000 labelled IDs against 110,000 expected training files. PR #29 now implements the approved internal 80/10/10 multi-label manifest generation; execute Notebook 04 in Colab and review the new output ZIP before accepting the manifests. Notebook 05's output ZIP was independently reviewed by Z.ai on 2026-12-06: 12 images, 33 target objects across all four classes, approximately 1.1e-13 px maximum round-trip error, and matching inspected visual overlays. Notebook 05 remains split-independent; its sampled QA is not a full manual corpus review.

## Output review

For each executed notebook, download its documented output ZIP from Colab and attach it in the project conversation. The notebook is not marked complete until outputs, row accounting, checksums and relevant visual evidence have been reviewed.


## Notebook 06 completion record — 2026-12-08

Notebook 06 is **COMPLETED / CLOSED (PASS)**. PRs #23, #24 and #25 are merged. The fresh Colab run passed runtime, dependency, source provenance, architecture initialization and synthetic forward stages. The exact membership report verified 110,000 unique labelled IDs against 110,000 expected training image files, with zero missing IDs, unexpected stems, duplicate stems or case-fold collisions. The run read zero image bytes for this audit. Z.ai independently reviewed the 19-file ZIP; all 18 checksum entries verified. The official YOLOX-S checkpoint remains BLOCKED pending separate weight-license clarification; it was not downloaded. The real-data batch was not run, and no training or parameter updates occurred. PR #29 adds manifest-generation code, but actual manifests await a fresh Colab run and owner review.
