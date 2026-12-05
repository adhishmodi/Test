# Colab notebooks

All notebooks in this directory are designed to open directly from GitHub in Google Colab. Each notebook must include a Colab badge pointing to its GitHub main-branch path.

## Approved notebook sequence

| Notebook | Purpose | Status |
|---|---|---|
| [01 — MIO-TCD dataset validation](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/01_mio_tcd_dataset_validation.ipynb) | Initial source inspection, class counts, image references, sampled checks and visual preview | Executed; output reviewed 2026-12-03 |
| [02 — MIO-TCD source inventory and full audit](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/02_mio_tcd_annotation_preprocessing.ipynb) | Full annotation/image resolution, decode, dimensions, bounds, duplicate and invalid-row audit | Executed; output reviewed 2026-12-05 |
| [03 — Class mapping and annotation conversion](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/03_mio_tcd_class_mapping_conversion.ipynb) | Apply canonical mapping config and convert valid mapped boxes to normalized XYWH | Corrected; final guard additions executed and latest output reviewed 2026-12-05 |
| [04 — Metadata review and deterministic split manifests](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/04_mio_tcd_split_manifests.ipynb) | Inspect README/CSV metadata and official split references before creating internal manifests | Executed; output reviewed 2026-12-05; blocked pending official split-semantics review; corrected blocker text in this PR |
| [05 — Visual QA and export](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/05_mio_tcd_visual_qa.ipynb) | Compare source pixel XYXY boxes with normalized XYWH round-trip overlays on a deterministic class-balanced sample | Created; split-independent; execution/output review pending |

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

\`\`\`markdown
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/adhishmodi/Test/blob/main/path/to/notebook.ipynb)
\`\`\`

## Reviewed execution evidence — 2026-12-05

- Notebook 02: 351,549 source rows audited; 110,000 annotated IDs resolved; zero decode errors; five zero-area invalid rows.
- Notebook 03: 313,961 target boxes converted; five mapped rows rejected; 37,583 rows explicitly ignored; 351,549 total source rows accounted for.
- Notebook 03 includes the canonical work_van → truck mapping and dataset-relative POSIX image paths. The latest run also passed the final path, normalized-range and complete-class-coverage assertions.
- Full output archives remain owner-held/private; they are not committed to GitHub.

Notebook 04's output ZIP was reviewed on 2026-12-05. It reported no grouping-column candidates or README grouping mentions, but it did identify README references to predefined train/test pools (110,000 training images and 27,743 testing images). It correctly generated no manifests pending official split-semantics review. The output reason string was imprecise and is corrected in this PR; rerun Notebook 04 after merge. Notebook 05 is deliberately split-independent and may be executed while the official split question is investigated.

## Output review

For each executed notebook, download its documented output ZIP from Colab and attach it in the project conversation. The notebook is not marked complete until outputs, row accounting, checksums and relevant visual evidence have been reviewed.
