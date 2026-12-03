# Changelog

All notable project changes are documented here.

## 2026-12-03

### P5.2 — Colab dataset validation workflow
- Standardized the active workflow: Kaggle hosts MIO-TCD Localization, Google Colab executes notebooks, and GitHub stores code/documentation.
- Added the first Colab-ready dataset validation notebook with a GitHub-hosted Open in Colab badge.
- Added checks for actual annotation schema/classes, image references, malformed boxes, sampled image dimensions/decode, and visual annotation overlays.
- Added MIO-TCD readiness and Colab execution guidance; explicitly retained licensing, class mapping and split semantics as unresolved gates pending source review.
- Rewrote the active training plan to remove BDD100K/Google Drive assumptions.
- Clarified that the existing experiment uploader is Kaggle-oriented and must be adapted before use from Colab.
- No model training, detector benchmark, dataset redistribution or PR merge was performed.

## 2026-12-02

### P5 — MIO-TCD dataset decision and experiment artifacts
- Owner selected MIO-TCD Localization to replace BDD100K as the active dataset.
- Added a reusable exporter for metrics, epoch history, object-level predictions, class report, confusion matrix, training curves and training log.
- Added greedy IoU-based object matching and sequential experiment run IDs.
- Added tests and GitHub Actions for the artifact helper.
- No model training or evaluation was completed.

## 2026-11-18

### P4 Batch 2 — Application scaffold
- Added the Python 3.12 backend dependency manifest and initial FastAPI application.
- Added liveness and PostgreSQL/Redis readiness endpoints under `/api/v1`.
- Added a backend liveness test and Ruff/pytest configuration.
- Added the React + TypeScript + Vite frontend scaffold and development API proxy.
- Updated Codespaces setup instructions.

### P4 Batch 1 — Development foundation
- Added the Codespaces devcontainer, Docker Compose PostgreSQL/Redis services, environment template and ignore rules.

## 2026-11-19

### P5 — Historical BDD100K research
- Recorded the earlier BDD100K dataset and YOLOX-S planning decisions. These are historical and superseded for the active dataset by the 2026-12-02 MIO-TCD owner decision.
