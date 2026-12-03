# P5 — Training Plan

| Field | Value |
|---|---|
| Project | Intelligent Traffic Monitoring System |
| Phase | P5 — Dataset Research and Model Baseline |
| Status | Dataset validation is the next execution gate; no model training has been completed |
| Active dataset | MIO-TCD Localization (owner-selected) |
| Dataset host | Kaggle |
| Execution environment | Google Colab |
| Code and documentation | GitHub: `adhishmodi/Test` |
| Detector | Not finalized; YOLOX-S is a candidate requiring revalidation |

## 1. Current execution workflow

1. Keep the dataset on Kaggle: [MIO-TCD Localization](https://www.kaggle.com/datasets/jimenavargasvega/mio-tcd-localization-para-entrenar).
2. Open the GitHub notebook in Colab using its **Open in Colab** badge.
3. Add `KAGGLE_USERNAME` and `KAGGLE_KEY` to Colab Secrets. Never place credentials in notebook source or outputs.
4. Download the dataset into Colab's temporary `/content` storage. Do not copy the dataset to GitHub or Google Drive.
5. Execute the validation notebook and review its actual output report and annotation preview.
6. Use the report to verify the license/terms, source classes, annotation coordinate convention, image references, split semantics and mapping to the project's four target categories.
7. Only after those findings are reviewed, prepare deterministic preprocessing and split manifests.
8. Revalidate detector candidates and run a small training pilot only after the data and model gates are approved.

Colab runtimes are temporary. After a runtime reset, download the dataset again. GPU availability, memory and session limits vary by account and time; dataset validation itself does not require a GPU.

## 2. Notebook sequence

| Notebook | Purpose | Status |
|---|---|---|
| [01 — MIO-TCD dataset validation](https://github.com/adhishmodi/Test/blob/main/notebooks/colab/01_mio_tcd_dataset_validation.ipynb) | Download from Kaggle, inspect data/annotations, validate image references and boxes, render samples, export a report | Prepared for owner execution |
| 02 — Annotation preprocessing | Class mapping, annotation conversion, reproducible split manifests, visual checks | Blocked on notebook 01 results |
| 03 — Detector environment and smoke test | Verify candidate model code, checkpoint provenance, dependencies and one-batch execution | Blocked on data/model review |
| 04 — Baseline training and evaluation | Train, evaluate and export real experiment artifacts | Blocked on successful pilot |

Every Colab-ready notebook must include a Colab badge linking to its GitHub `main`-branch path. Open the notebook through that badge rather than copying cells manually.

## 3. Dataset validation acceptance criteria

- [ ] Kaggle download succeeds using Colab Secrets; no credential values appear in output.
- [ ] Dataset README and all top-level folders/files are inspected.
- [ ] Annotation schema/header is verified from the actual file.
- [ ] Actual class names and object counts are captured.
- [ ] Image references resolve; missing/ambiguous references are investigated.
- [ ] Invalid, non-finite and zero-area boxes are counted and reviewed.
- [ ] Pixel-coordinate bounds and image decoding are checked on a documented sample.
- [ ] Annotated sample images are visually reviewed.
- [ ] Original dataset license and usage conditions are located and reviewed.
- [ ] Official split definitions and leakage implications are verified.
- [ ] The mapping to car, motorcycle, bus and truck is explicitly approved.
- [ ] No training is claimed from this validation run.

## 4. Preprocessing plan — pending evidence

Do not finalize the converter until notebook 01 establishes the real schema and coordinate semantics.

Expected future work:
- Preserve original source labels and IDs in a mapping record.
- Decide explicitly how non-target source classes are handled.
- Validate image paths and image dimensions.
- Reject or separately report malformed boxes; never silently repair annotations.
- Convert coordinates to the selected detector format with deterministic tests.
- Create fixed train/validation/evaluation manifests using verified source split semantics.
- Prevent related frames/sequences from crossing splits when source metadata supports grouping.
- Render converted labels and compare them with original annotations.
- Keep raw data and converted full-dataset labels outside Git.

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

**Next action:** Execute `notebooks/colab/01_mio_tcd_dataset_validation.ipynb` in Colab and return `mio_tcd_validation_outputs.zip` for review.

No model training, detector benchmark or evaluation has been performed yet.
