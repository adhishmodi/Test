## 2026-12-10 — PR #29 deterministic MIO-TCD split manifests
- Replaced the historical hash-based split config with the owner-approved 80/10/10 policy: 88,000 train, 11,000 validation and 11,000 internal test images; seed 42.
- Added deterministic multi-label image-presence allocation for car, motorcycle, bus and truck, preserving every negative image and enforcing exact partition sizes.
- Added manifest validation for complete unique image membership, duplicate paths, dataset-relative paths, unknown classes, count drift and deterministic reruns.
- Added per-split image/class/object summaries and source/config/manifest SHA-256 provenance.
- Updated Notebook 04 to recheck grouping metadata and the 110,000-image labelled pool before generating manifests; reviewed README split references no longer block the resolved policy.
- Added unit tests and updated current-state documentation. No Colab execution, actual manifest generation, dataset upload, training, checkpoint download or model evaluation occurred.

# Changelog

## 2026-12-06 — Notebook 04 blocker correction and Notebook 05 output review
- Rechecked both owner-provided output ZIPs through the independent Z.ai review report shared by the project owner.
- Notebook 04: confirmed no grouping-column candidates or README grouping references; README official/predefined split and submission references are the actual metadata-gate trigger. The reviewed package reports 110,000 labelled training images (`gt_train.csv`, 351,549 rows), a 27,743-image test pool without public ground truth in the inspected package, and prediction-format `your_result_*.csv` templates (220,360 train rows; 55,529 test rows) that must not be used as labels. No manifests were generated.
- Corrected Notebook 04's blocker reason and next-step guidance so it distinguishes grouping metadata from official split/submission references. Rerun is required after merge.
- Notebook 05: output manifests/checksums passed; 12 sampled images, 33 target objects across all four classes, approximately 1.1e-13 px maximum XYXY↔XYWH round-trip error, and inspected overlays passed visual review. Marked sampled QA reviewed, not full manual corpus review.
- Updated dataset readiness/research, training plan, P5.3 plan and notebook index. Added a dedicated Z.ai + ChatGPT collaboration guide.
- No split manifests, detector training, model evaluation or deployment are authorized by this update.

## 2026-12-05 — Notebook 04 metadata gate reviewed; Notebook 05 added
- Reviewed the Notebook 04 output ZIP: README and three source CSV files were inventoried with hashes, schemas, row counts and samples.
- No grouping-column candidates or explicit README grouping mentions were reported; README references to the predefined 110,000-image training and 27,743-image testing pools caused the safe metadata block. No split manifests were generated.
- Corrected Notebook 04's explanation so it identifies README split references rather than incorrectly claiming grouping metadata was detected; rerun is required after merge.
- Added Notebook 05 for split-independent visual QA of source XYXY versus normalized XYWH round-trip overlays on a deterministic class-balanced sample.
- Updated README, training plan, dataset research/readiness, notebook index and P5.3 plan.
- Notebook 05 has not been executed; no visual QA results, split manifests, detector training or model evaluation are claimed.

## 2026-12-05 — Notebook 03 final rerun reviewed; Notebook 04 added
- Reviewed the latest Notebook 03 output ZIP; final path, normalized-range, source-class-coverage and row-accounting checks passed for the supplied dataset snapshot.
- Added Notebook 04 with a docs-first contract for README/CSV metadata inspection and deterministic split-manifest generation.
- Notebook 04 blocks manifest creation when possible camera/sequence/video/group identifiers require interpretation; otherwise it uses the approved internal image-level hash policy and records its leakage limitation.
- Updated README, training plan, dataset readiness/research, notebook index and P5.3 plan.
- Notebook 04 has not yet been executed; no split manifests have been reviewed or accepted. No model training/evaluation performed.


## 2026-12-05 — Notebook 02/03 execution results reviewed
- Reviewed the owner-provided Notebook 02 full-corpus audit ZIP: 351,549 source rows, 110,000 annotated image IDs resolved, 137,743 images discovered, zero unresolved IDs, zero image decode errors and five zero-area invalid annotations.
- Reviewed the corrected Notebook 03 output ZIP: 313,961 target annotations converted, five mapped target rows rejected and 37,583 source rows explicitly ignored.
- Verified exact row accounting (313,961 + 5 + 37,583 = 351,549), all 11 source classes, including work_van → truck, dataset-relative POSIX image paths and normalized values within [0,1].
- Updated project documentation to mark Notebooks 02 and 03 executed/reviewed.
- Notebook 04 remains planned only; source README/CSV metadata and grouping semantics must be inspected and documented before notebook creation.
- No split manifests, detector training or model evaluation were performed. The final Notebook 03 assertions added in PR #18 still require a Colab rerun after merge.

## 2026-12-05 — P5.3 documentation and Notebook 03 correction
- Reconciled the notebook sequence across README, notebook index, training plan and P5.3 plan.
- Recorded that the previous Notebook 03 output is superseded because it ignored the approved work_van → truck mapping and wrote absolute Colab paths.
- Clarified the approved 11-source-class mapping, internal split policy and remaining source/license limitations.
- Added a mandatory docs-first gate before creating or renumbering notebooks.
- Corrected Notebook 03 to use the canonical mapping configuration, portable relative paths, full row accounting and shared audit checks.
- Hardened image resolution so duplicate filenames are treated as ambiguous rather than silently overwritten.
- No split manifests, model training or model evaluation were performed.

## 2026-12-03 — P5.3 implementation started
- Recorded the official MIO-TCD CC BY-NC-SA 4.0 terms and citation requirement; Kaggle mirror terms remain a separate verification item.
- Versioned the four-class mapping and internal split policy with documented limitations.
- Added MIO-TCD source inventory and full annotation audit utilities, unit tests and Colab notebook 02.
- No training, detector conversion or model evaluation performed.

## 2026-12-03 — P5.2 validation results reviewed
- Recorded the owner-provided validation output: 351,549 annotations, 110,000 annotated image IDs, 137,743 discovered image files and zero missing/ambiguous annotated IDs.
- Recorded all 11 source classes and their observed counts.
- Documented five zero-area boxes and the 1,000-image sampled dimension/decode audit.
- Clarified that full annotation-to-image bounds, coordinate semantics, Kaggle mirror terms and official split semantics still require source verification.
- Updated dataset readiness, dataset research, training plan and notebook index.

## 2026-12-02 — P5 dataset decision and experiment artifacts
- Owner selected MIO-TCD Localization to replace BDD100K as the active dataset.
- Added a reusable exporter for metrics, epoch history, object-level predictions, class report, confusion matrix, training curves and training log.
- Added greedy IoU-based object matching and sequential experiment run IDs.
- Added tests and GitHub Actions for the artifact helper.
- No model training or evaluation was completed.

## 2026-11-18 — P4 application foundation
- Added the Python backend and React + TypeScript + Vite frontend scaffolds.
- Added Codespaces development container, Docker Compose PostgreSQL/Redis services, environment template and setup guidance.

## 2026-11-19 — Historical BDD100K research
- Recorded the earlier BDD100K dataset and YOLOX-S planning decisions. BDD100K is historical and superseded as the active dataset by the 2026-12-02 MIO-TCD owner decision.
