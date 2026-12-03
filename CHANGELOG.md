# Changelog

## 2026-12-03 — P5.3 implementation started
- Recorded official MIO-TCD CC BY-NC-SA 4.0 terms and citation requirement; Kaggle mirror terms remain a separate verification item.
- Approved and versioned the four-class mapping and internal split policy with documented limitations.
- Added MIO-TCD source inventory and full annotation audit utilities, unit tests, and Colab notebook 02.
- No training, detector conversion, or model evaluation performed.

All notable project changes are documented here.

## 2026-12-03

### P5.2 — Colab dataset validation results reviewed
- Recorded the owner-provided validation output: 351,549 annotations, 110,000 annotated image IDs, 137,743 discovered image files and zero missing/ambiguous annotated IDs.
- Recorded all 11 source classes and their observed counts.
- Documented five zero-area boxes and the 1,000-image sampled dimension/decode audit.
- Clarified that full annotation-to-image bounds, coordinate semantics, licensing, class mapping and official split semantics remain unresolved.
- Updated dataset readiness, dataset research, training plan and notebook index.

### P5.3 — Annotation preprocessing plan
- Added a staged preprocessing proposal covering full image-bound validation, approved class mapping, invalid-box quarantine, deterministic conversion, split manifests and visual QA.
- No preprocessing code, training, model evaluation or dataset redistribution was performed.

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
