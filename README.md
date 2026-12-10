# Intelligent Traffic Monitoring System

ML Project 2 — portfolio-grade computer-vision system for vehicle detection, tracking, traffic counting, density and congestion analysis.

## Current Colab workflow

Kaggle hosts the MIO-TCD Localization dataset → Google Colab executes the notebooks → GitHub stores source code, documentation and reviewed summaries.

Start with [Notebook 01 — dataset validation](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/01_mio_tcd_dataset_validation.ipynb).

### Notebook sequence

1. **Notebook 01 — Dataset validation:** executed and reviewed.
2. **Notebook 02 — Source inventory and full annotation audit:** executed; full-corpus output ZIP reviewed 2026-12-05.
3. **Notebook 03 — Approved class mapping and annotation conversion:** corrected implementation and final guard additions executed; latest output ZIP reviewed 2026-12-05. All 11 source labels are accounted for, including work_van → truck; paths are dataset-relative and row accounting passes.
4. **Notebook 04 — Metadata review and deterministic split manifests:** executed; output ZIP reviewed 2026-12-05 and independently rechecked 2026-12-06. No grouping columns/references were found, but README references to predefined train/test pools and submission files correctly blocked manifest generation. The reviewed package indicates 110,000 labelled training images (`gt_train.csv`, 351,549 annotation rows) and a 27,743-image test pool without public ground truth in the inspected package. The `your_result_*.csv` files are prediction-format templates, not labels. No manifests were generated; rerun the corrected notebook after its documentation/code correction is merged.
5. **Notebook 05 — Visual QA and export:** executed; output ZIP independently reviewed by Z.ai on 2026-12-06. Twelve sampled images and 33 target objects cover all four classes; maximum coordinate round-trip error is approximately 1.1e-13 pixels. The sampled visual QA passed; it is not full manual corpus review.
6. **Notebook 06 — Detector environment and YOLOX-S smoke test:** COMPLETED and CLOSED. PRs #23, #24 and #25 are merged. Fresh Colab execution on 2026-12-08 passed; Z.ai independently reviewed the run. YOLOX-S architecture initialization and synthetic forward passed. The exact labelled-image membership audit passed (110,000/110,000 IDs matched; zero missing/unexpected stems). Checkpoint weights remain blocked pending separate licensing clarification; no checkpoint was downloaded, no real batch was run and no training/split manifests were created. See the [notebook](notebooks/colab/06_yolox_detector_smoke_test.ipynb) and [implementation plan](docs/NOTEBOOK_06_DETECTOR_SMOKE_TEST_PLAN.md) for the completion record.
7. **Notebook 07 — Baseline training and evaluation:** plan documented; implementation and training require separate owner approval.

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
- [Notebook 06 — Detector environment and YOLOX-S smoke test plan](docs/NOTEBOOK_06_DETECTOR_SMOKE_TEST_PLAN.md)
- [Notebook 06 — execution evidence reconciliation](docs/NOTEBOOK_06_EXECUTION_RECONCILIATION.md)
- [Notebook 07 — follow-up PR briefs](docs/NOTEBOOK_07_FOLLOWUP_PR_BRIEFS.md)
- [Dataset research](DATASET_RESEARCH.md)
- [Dataset readiness](DATASET_READINESS.md)
- [P5.3 annotation preprocessing plan](P5_3_ANNOTATION_PREPROCESSING_PLAN.md)
- [Model baseline research](MODEL_BASELINE.md)
- [Colab notebook index](notebooks/README.md)
- [Architecture decisions](DECISIONS.md)
- [AI collaboration rules](AI_COLLABORATION.md)
- [Z.ai + ChatGPT side-by-side workflow](ZAI_COLLABORATION.md)
