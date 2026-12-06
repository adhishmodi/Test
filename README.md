# Intelligent Traffic Monitoring System

ML Project 2 — portfolio-grade computer-vision system for vehicle detection, tracking, traffic counting, density and congestion analysis.

## Current Colab workflow

Kaggle hosts the MIO-TCD Localization dataset → Google Colab executes the notebooks → GitHub stores source code, documentation and reviewed summaries.

Start with [Notebook 01 — dataset validation](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/01_mio_tcd_dataset_validation.ipynb).

### Notebook sequence

1. **Notebook 01 — Dataset validation:** executed and reviewed.
2. **Notebook 02 — Source inventory and full annotation audit:** executed; full-corpus output ZIP reviewed 2026-12-05.
3. **Notebook 03 — Approved class mapping and annotation conversion:** corrected implementation and final guard additions executed; latest output ZIP reviewed 2026-12-05. All 11 source labels are accounted for, including work_van → truck; paths are dataset-relative and row accounting passes.
4. **Notebook 04 — Metadata review and deterministic split manifests:** executed; output ZIP reviewed 2026-12-05. No grouping columns/references were found, but README references predefined train/test files, so manifest generation was correctly blocked pending official split-semantics review. The original summary reason was imprecise and is corrected in this PR; rerun Notebook 04 after merge.
5. **Notebook 05 — Visual QA and export:** created. It independently checks source-vs-normalized-box overlays on the labelled `gt_train.csv` pool and does not consume or create split manifests. Execution/output review pending.
6. **Notebook 06 — Detector environment and smoke test:** later model-compatibility stage.
7. **Notebook 07 — Baseline training and evaluation:** blocked until data, split, model and license gates pass.

See the [Colab notebook index](notebooks/README.md) and [training plan](TRAINING_PLAN.md) for prerequisites and status.

### First execution

1. Open a notebook through its Colab badge.
2. Add KAGGLE_USERNAME and KAGGLE_KEY to Colab Secrets and enable notebook access.
3. Accept any dataset access/usage conditions on the [Kaggle dataset page](https://www.kaggle.com/datasets/jimenavargasvega/mio-tcd-localization-para-entrenar).
4. Run the notebook from top to bottom.
5. Download the output ZIP from Colab and share it for review.

Do not upload the dataset, raw images, full derived annotation files, credentials or model weights to the public GitHub repository.

## Project documentation

- [Training plan](TRAINING_PLAN.md)
- [Dataset research](DATASET_RESEARCH.md)
- [Dataset readiness](DATASET_READINESS.md)
- [P5.3 annotation preprocessing plan](P5_3_ANNOTATION_PREPROCESSING_PLAN.md)
- [Model baseline research](MODEL_BASELINE.md)
- [Colab notebook index](notebooks/README.md)
- [Architecture decisions](DECISIONS.md)
- [AI collaboration rules](AI_COLLABORATION.md)
