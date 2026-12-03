# P5.3 — MIO-TCD Annotation Preprocessing Plan

| Field | Value |
|---|---|
| Project | Intelligent Traffic Monitoring System |
| Phase | P5 — Dataset Research and Model Baseline |
| Task | P5.3 — Annotation preprocessing |
| Status | **Proposed — awaiting owner approval and prerequisite decisions** |
| Dataset | MIO-TCD Localization |
| Execution | Google Colab |
| Source data | Kaggle; downloaded to temporary Colab storage |
| Code/docs | GitHub: `adhishmodi/Test` |

## 1. Objective

Build a reproducible preprocessing pipeline that converts verified MIO-TCD Localization annotations into a detector-ready dataset for the project's four target categories: car, motorcycle, bus and truck.

The pipeline must preserve source traceability, validate every annotation against its actual image dimensions, apply only an owner-approved class mapping, handle invalid boxes explicitly, and produce deterministic manifests and visual QA artifacts.

P5.3 is data engineering and validation only. It does not train a detector, select a final model, publish weights or claim model performance.

## 2. Evidence carried forward from P5.2

The owner-provided Colab output ZIP reports:

| Metric | Result |
|---|---:|
| Annotation rows in `gt_train.csv` | 351,549 |
| Unique annotated image IDs | 110,000 |
| Image files discovered | 137,743 |
| Missing/ambiguous annotated IDs | 0 |
| Invalid/non-finite/zero-area boxes | 5 |
| Images in dimension/decode sample | 1,000 |
| Issues in that sample | 0 |
| Visual preview images | 12 |
| Source classes | 11 |

Observed source distribution:

| Source label | Count |
|---|---:|
| car | 233,497 |
| pickup_truck | 44,283 |
| motorized_vehicle | 25,845 |
| bus | 10,598 |
| articulated_truck | 9,301 |
| work_van | 8,709 |
| pedestrian | 7,128 |
| single_unit_truck | 5,741 |
| non-motorized_vehicle | 2,350 |
| bicycle | 2,260 |
| motorcycle | 1,837 |

The five known invalid rows are in `DATASET_READINESS.md`. They contain zero-width or zero-height boxes. Do not silently repair them.

The dimension audit sampled 1,000 images only and includes at least 720×480 and 342×228 images. Aggregate box coordinate maxima are not sufficient to prove that every annotation is within its corresponding image. P5.3 must perform the full join and bounds check.

## 3. Prerequisites — must be resolved before implementation

### Gate A — source terms and provenance

- Review the Kaggle dataset page terms and original MIO-TCD source documentation/license.
- Record the exact terms, source URL, retrieval date and permitted use.
- Verify whether preprocessing, derived labels, public portfolio demonstrations and trained weights may be used/shared.
- Do not redistribute source data or derived dataset archives while rights remain unclear.

### Gate B — annotation schema and coordinate convention

- Inspect the source README and authoritative annotation documentation.
- Confirm whether `xmin,ymin,xmax,ymax` are pixel coordinates.
- Confirm whether right/bottom boundaries are inclusive or exclusive.
- Confirm the coordinate origin and expected image-size convention.
- Confirm whether the CSV has additional files/splits or metadata that affect interpretation.
- Do not infer the convention solely from a handful of overlays.

### Gate C — owner-approved class mapping

The source taxonomy is known, but target mapping is not. The following is a **discussion draft, not an implementation decision**:

| Source label | Count | Possible handling | Status |
|---|---:|---|---|
| car | 233,497 | car | Candidate; owner approval required |
| motorcycle | 1,837 | motorcycle | Candidate; owner approval required |
| bus | 10,598 | bus | Candidate; owner approval required |
| pickup_truck | 44,283 | truck | Candidate; owner approval required |
| articulated_truck | 9,301 | truck | Candidate; owner approval required |
| single_unit_truck | 5,741 | truck | Candidate; owner approval required |
| work_van | 8,709 | truck or ignore | Ambiguous; owner decision required |
| motorized_vehicle | 25,845 | ignore or other policy | Generic category; owner decision required |
| pedestrian | 7,128 | ignore | Confirm explicit non-target policy |
| non-motorized_vehicle | 2,350 | ignore | Confirm explicit non-target policy |
| bicycle | 2,260 | ignore | Confirm explicit non-target policy |

No source category may be silently discarded. If a source label is ignored, document that decision and its effect on the training examples. A final mapping file must define stable contiguous target IDs and class names in one canonical order used by training, evaluation and inference.

### Gate D — official split and leakage policy

- Inspect the full dataset directory and documentation for official split files.
- Establish what `gt_train.csv` represents; do not assume it is the complete dataset or a canonical training split.
- Determine whether IDs correspond to independent still images or frames from sequences/videos.
- If sequence, camera or temporal metadata exists, decide a grouping strategy that prevents related frames crossing train/validation/test.
- Prefer official, documented splits when they are usable and appropriate.
- If no suitable official evaluation split exists, propose a reproducible group-aware split and obtain owner approval before generating manifests.
- Record random seed, grouping key, ratios, counts and checksums.

## 4. Proposed implementation sequence

### Batch 1 — Source inventory and schema contract

1. Download the dataset from Kaggle into Colab temporary storage using Colab Secrets.
2. Inventory all annotation files, image directories, metadata and documentation.
3. Verify CSV headers, data types, duplicate rows and image ID normalization.
4. Record image extensions and image-dimension distribution.
5. Produce a machine-readable source schema report.

**Acceptance:** actual files and schema are enumerated; assumptions are separated from verified facts.

### Batch 2 — Full annotation integrity audit

1. Resolve every annotated image ID to exactly one image path.
2. Read each referenced image's actual width and height.
3. Validate numeric fields and finite coordinates.
4. Check positive box width/height.
5. Check image bounds using the verified coordinate convention.
6. Detect duplicate annotations and exact duplicate rows.
7. Classify each issue with a stable reason code.
8. Export complete diagnostics without modifying source annotations.

Known five zero-area boxes must appear in the diagnostics. The pipeline must not silently drop or clip them.

**Acceptance:** every source annotation is accounted for as valid, duplicate, or explicitly invalid with a reason; no unresolved image references remain.

### Batch 3 — Approved class mapping

1. Store the owner-approved mapping in a single versioned configuration file.
2. Define stable contiguous target IDs and canonical names.
3. Define explicit handling for every one of the 11 source labels.
4. Calculate retained/ignored object counts by source label and target class.
5. Fail fast if an unknown source label appears.
6. Add tests proving that mapping is deterministic and identical across runs.

**Acceptance:** mapping is complete, owner-approved, versioned and tested. No silent class loss.

### Batch 4 — Annotation conversion

1. Implement a pure conversion function from verified source coordinates to the selected detector format.
2. Keep source coordinates and labels unchanged in the source audit data.
3. Convert only valid, mapped annotations.
4. Exclude invalid boxes from training output while retaining them in the audit report.
5. Do not clip, resize or normalize coordinates unless the selected detector format explicitly requires it.
6. Document the conversion formula and coordinate convention.
7. Add unit tests for boundary cases, image sizes, zero-area boxes, invalid values and round-trip behavior where applicable.

The target detector format is not finalized. YOLO normalized center-width-height is a candidate only if the selected detector requires it; do not assume YOLOX or Ultralytics formats are interchangeable.

**Acceptance:** conversion tests pass and independently checked examples match the documented formula.

### Batch 5 — Split manifests

1. Apply the approved official/group-aware split policy.
2. Ensure there is no forbidden group overlap between splits.
3. Ensure every manifest image path resolves.
4. Report image and object counts per split and target class.
5. Record the random seed, mapping version, source annotation checksum and manifest checksum.
6. Keep the split deterministic and fail if reruns unexpectedly change outputs.

**Acceptance:** train/validation/evaluation manifests are complete, reproducible and free of prohibited group leakage.

### Batch 6 — Visual QA and export

1. Render source annotations and converted annotations for the same selected images.
2. Include examples from every target class and difficult edge cases.
3. Include small objects, crowded scenes, different image dimensions and boxes near image boundaries.
4. Generate a contact sheet and per-image comparison outputs.
5. Review class labels, box alignment, coordinate scaling and image path correctness.
6. Export a final preprocessing report and artifact manifest.

**Acceptance:** visual review finds no unexplained conversion shifts, label swaps or missing mapped objects; unresolved cases are documented.

## 5. Proposed notebook and code layout

Subject to repository inspection during implementation:

- `notebooks/colab/02_mio_tcd_annotation_preprocessing.ipynb` — user-facing Colab workflow and report.
- `ml/data/mio_tcd/schema.py` — verified schema definitions.
- `ml/data/mio_tcd/inventory.py` — source inventory and image resolution.
- `ml/data/mio_tcd/validation.py` — annotation and image-bound checks.
- `ml/data/mio_tcd/mapping.py` — approved class mapping.
- `ml/data/mio_tcd/conversion.py` — detector-format conversion.
- `ml/data/mio_tcd/splits.py` — deterministic split manifests.
- `ml/data/mio_tcd/reporting.py` — reports and visual QA outputs.
- `configs/data/mio_tcd_class_mapping.yaml` — owner-approved mapping.
- `tests/ml/data/mio_tcd/` — unit and integration tests.

These paths are proposed. Confirm the current repository layout and existing utilities before adding files; reuse existing code where appropriate and avoid duplicate implementations.

## 6. Expected artifacts

Keep these in Colab runtime storage or another explicitly approved private storage location; do not commit full-dataset outputs to GitHub:

- `source_inventory.json`
- `schema_report.json`
- `annotation_audit.csv`
- `invalid_annotations.csv`
- `class_mapping_report.csv`
- `split_manifest_train.csv`
- `split_manifest_val.csv`
- `split_manifest_test.csv` (only if the approved split policy defines it)
- `preprocessing_summary.json`
- `visual_qa_contact_sheet.png`
- `artifact_manifest.json`

GitHub may store the notebook, source code, tests, mapping configuration after approval, documentation and small curated non-sensitive summaries. Do not commit dataset images, original annotation archives, full derived labels, model weights, credentials or caches.

## 7. Testing strategy

- Unit tests for parsing, ID normalization, class mapping, box validity and coordinate conversion.
- Boundary tests for boxes at image edges and images with different dimensions.
- Integration test on a small, fixed fixture independent of the private/full dataset.
- Determinism test: same source, config and seed produce identical manifests and summaries.
- Negative tests for unknown classes, missing images, duplicate IDs, non-finite coordinates and malformed boxes.
- Visual QA comparisons against source overlays.
- Colab smoke execution on a small sample before full processing.

Report each check as Passed, Failed, Blocked or Not executed. Do not claim full-corpus success from a sample run.

## 8. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Incorrect class merging | Require explicit owner-approved mapping and counts |
| Incorrect coordinate convention | Verify source documentation and test boundary cases |
| Mixed image dimensions | Join every annotation to its image dimensions |
| Silent annotation loss | Account for every row and export reason-coded diagnostics |
| Sequence leakage | Verify metadata and enforce group-aware splits where possible |
| Non-reproducible manifests | Pin seed, mapping version and source/config checksums |
| License restrictions | Resolve dataset terms before public redistribution or model publication |
| Colab runtime reset | Re-download from Kaggle; keep code/config in GitHub and artifacts in approved storage |

## 9. Out of scope

- Model architecture selection or training.
- Hyperparameter tuning.
- mAP, precision/recall or detector benchmarking.
- Tracking, vehicle counting or congestion analytics.
- Uploading datasets or weights to GitHub.
- Deploying the application.

## 10. Definition of done

P5.3 is complete only when:
- All prerequisite owner/source decisions are resolved.
- Full image-reference and annotation-bounds validation is complete.
- Every source class has an approved mapping/ignore rule.
- Invalid annotations are reported and handled explicitly.
- Conversion tests pass.
- Deterministic manifests are generated and checked for leakage.
- Visual QA is reviewed and accepted.
- Reports and checksums are exported.
- Documentation is updated and the implementation PR passes review.

**Approval boundary:** This document is a proposal. No preprocessing code or notebook has been implemented by this plan. Owner approval of the plan and the specific class/split decisions is required before implementation.
