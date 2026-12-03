# P5 — Training Plan

| Field | Value |
|---|---|
| Project | Intelligent Traffic Monitoring System |
| Phase | P5 — Dataset Research and Model Baseline |
| Status | P5.2 reviewed; P5.3 source audit implementation in progress |
| Active dataset | MIO-TCD Localization |
| Dataset host | Kaggle |
| Execution environment | Google Colab |
| Code and documentation | GitHub: `adhishmodi/Test` |
| Detector | Not finalized; YOLOX-S is a candidate requiring revalidation |

## 1. Current execution workflow

1. Keep the dataset on Kaggle: [MIO-TCD Localization](https://www.kaggle.com/datasets/jimenavargasvega/mio-tcd-localization-para-entrenar).
2. Open the GitHub notebook in Colab using its **Open in Colab** badge.
3. Add `KAGGLE_USERNAME` and `KAGGLE_KEY` to Colab Secrets. Never place credentials in notebook source or outputs.
4. Download the dataset into Colab's temporary `/content` storage. Do not copy the dataset to GitHub or Google Drive.
5. Execute notebook 01 and review its report and annotation preview. **Completed 2026-12-03.**
6. Use the approved class mapping and documented split policy; complete the full image-reference/bounds audit and review its output before conversion.
7. Implement deterministic preprocessing and split manifests only after the relevant decisions are approved.
8. Revalidate detector candidates and run a small training pilot only after data and model gates are approved.

Colab runtimes are temporary. After a runtime reset, download the dataset again. GPU availability, memory and session limits vary by account and time; dataset validation and preprocessing do not inherently require a GPU.

## 2. Notebook sequence

| Notebook | Purpose | Status |
|---|---|---|
| [01 — MIO-TCD dataset validation](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/01_mio_tcd_dataset_validation.ipynb) | Download from Kaggle, inspect data/annotations, validate image references and sampled boxes, render samples, export report | Executed; results reviewed |
| [02 — Annotation preprocessing](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/02_mio_tcd_annotation_preprocessing.ipynb) | Approved class mapping, full bounds validation, annotation conversion, reproducible split manifests, visual checks | Planned; blocked on owner decisions and source verification |
| 03 — Detector environment and smoke test | Verify candidate model code, checkpoint provenance, dependencies and one-batch execution | Blocked on P5.3 and model review |
| 04 — Baseline training and evaluation | Train, evaluate and export real experiment artifacts | Blocked on successful pilot |

Every Colab-ready notebook must include a Colab badge linking to its GitHub `main`-branch path. Open the notebook through that badge rather than copying cells manually.

## 3. P5.2 validation results

The owner-provided output package recorded:
- 351,549 annotation rows and 110,000 unique annotated image IDs.
- 137,743 image files discovered.
- 0 missing/ambiguous annotated image IDs.
- 5 zero-area boxes (four zero-width and one zero-height).
- 1,000 sampled images with 0 reported decode/dimension issues.
- 12 annotated preview images.
- 11 source classes; distribution is recorded in `DATASET_READINESS.md`.

This is not a full-corpus coordinate-bounds audit. Sampled image dimensions include both 720×480 and 342×228 images. Do not infer that all boxes are valid based only on aggregate coordinate maxima.

## 4. P5.3 — Annotation preprocessing plan

The approved decisions and implementation sequence are in [P5_3_ANNOTATION_PREPROCESSING_PLAN.md](P5_3_ANNOTATION_PREPROCESSING_PLAN.md).

Planned work:
- Verify source documentation and coordinate semantics.
- Complete the annotation-to-image dimension join and bounds checks.
- Preserve all original labels and annotation rows in an immutable source view.
- Apply only the owner-approved source-to-project class mapping.
- Quarantine/report malformed boxes; never silently repair them.
- Convert coordinates to the selected detector format with unit tests.
- Resolve official source splits and leakage risks before creating manifests.
- Create deterministic manifests and record seeds, source checksums and mapping version.
- Render converted labels and compare them against source overlays.
- Keep source data and full-dataset derived labels outside Git.

P5.3 is a data-preparation task only. It does not train a detector or claim model performance.

## 5. Model baseline — pending revalidation

YOLOX-S is a previously considered candidate, not yet a confirmed MIO-TCD-compatible final choice. Before training:
- Verify the exact repository, package version and custom-dataset path.
- Verify pretrained checkpoint source, checksum and separate license terms.
- Confirm annotation conversion and class ordering.
- Inspect Colab GPU model, VRAM, RAM, Python, PyTorch and CUDA versions.
- Run a one-batch forward/loss/backward smoke test.
- Record measured memory and execution time.
- Compare a smaller detector only if resource constraints or measured results justify it.

Do not install or train a candidate based solely on the old BDD100K recipe.

## 6. Experiment outputs

The existing experiment exporter in `kaggle/experiment_logger.py` and `kaggle/sync_results.py` was originally written for Kaggle-hosted execution. Before using it from Colab, its runtime integration and destination naming must be adapted and tested. Do not run it from Colab unchanged.

For completed training runs, retain curated artifacts such as:
- `metrics.json` with actual evaluator measurements.
- `training_history.csv`.
- `classification_report.txt`.
- `confusion_matrix.png`.
- `training_curves.png`.
- `predictions.csv`.
- `training.log`.
- `sync_manifest.json`.

Never fabricate metrics or predictions. The object-level confusion matrix/report is diagnostic and does not replace detector AP/mAP. Never upload datasets, raw media, weights, checkpoints, credentials or caches to GitHub.

## 7. Current status

**Next action:** Run notebook 02 in Colab and share `mio_tcd_p5_3_audit_outputs.zip` for review. Do not start detector training.

No model training, detector benchmark or evaluation has been performed.
