# P5.3 — MIO-TCD Annotation Preprocessing Plan

| Field | Value |
|---|---|
| Project | Intelligent Traffic Monitoring System |
| Phase | P5.3 — Annotation preprocessing |
| Status | Batches 1–4 executed/reviewed; Notebook 04 metadata review completed; Notebook 05 sampled visual QA passed; Notebook 06 exact labelled-image membership audit passed 2026-12-08; split manifests not generated |
| Active dataset | MIO-TCD Localization |
| Execution | Google Colab |
| Source host | Kaggle |
| Last updated | 2026-12-08 |

## 1. Objective and scope

Prepare a reproducible, auditable dataset pipeline for the four project classes: car, motorcycle, bus and truck. Preserve source traceability, validate every annotation against its actual image, apply the owner-approved mapping, handle invalid rows explicitly, generate deterministic manifests only after metadata review, and complete visual QA.

P5.3 is data engineering only. It does not train a detector, choose a final model, publish weights, measure mAP or claim model performance.

## 2. Evidence carried forward from P5.2

Notebook 01 output reviewed on 2026-12-03:

| Metric | Result |
|---|---:|
| Annotation rows | 351,549 |
| Unique annotated image IDs | 110,000 |
| Image files discovered | 137,743 |
| Missing/ambiguous annotated IDs | 0 |
| Invalid/non-finite/zero-area boxes | 5 |
| Sampled image dimension/decode audit | 1,000 images; 0 issues |
| Visual previews | 12 |
| Source classes | 11 |

The five known invalid rows are documented in DATASET_READINESS.md. They contain zero-width or zero-height boxes and must not be silently repaired.

The sampled image audit included at least 720×480 and 342×228 images. Full-corpus annotation/image bounds validation is a separate requirement.

## 3. Approved data decisions and limitations

### 3.1 License and provenance

The official MIO-TCD dataset page was reviewed on 2026-12-03 and states CC BY-NC-SA 4.0. It requests citation of Luo et al., MIO-TCD: A new benchmark dataset for vehicle classification and localization (2018).

- Official page: https://tcd.miovision.com/challenge/dataset.html
- Paper DOI: https://doi.org/10.1109/TIP.2018.2848705
- The Kaggle mirror's independent terms remain unverified.
- Do not redistribute source images, archives, full derived labels or trained weights until the applicable terms for each artifact are confirmed.

### 3.2 Coordinate contract

The current shared audit utility uses pixel_xyxy_exclusive: top-left origin, positive extents, and right/bottom coordinates bounded by image width/height. This is the project's operational interpretation of the observed CSV schema and existing validation implementation. The upstream loader/source code has not yet been independently inspected; do not claim that the official loader convention has been confirmed.

### 3.3 Owner-approved class mapping

The canonical mapping is configs/data/mio_tcd_class_mapping.json, version 1.0.0.

| Source label | Handling |
|---|---|
| car | car |
| motorcycle | motorcycle |
| bus | bus |
| pickup_truck | truck |
| articulated_truck | truck |
| single_unit_truck | truck |
| work_van | truck |
| motorized_vehicle | ignore |
| pedestrian | ignore |
| non-motorized_vehicle | ignore |
| bicycle | ignore |

Target IDs: car=0, motorcycle=1, bus=2, truck=3.

Every source class must be present in the configuration. Unknown labels are fatal. Ignored labels remain included in class reports and row accounting. The previous Notebook 03 implementation incorrectly ignored work_van; this plan and the configuration are authoritative.

### 3.4 Split policy

The existing `configs/data/mio_tcd_split_policy.json` (version 1.0.0) contains an earlier deterministic hash-assignment policy and seed `mio-tcd-p5-3-v1`; it is not yet reconciled with the owner's selected policy below. For future manifest implementation, use 80% train, 10% validation and 10% internal test (88,000/11,000/11,000), deterministic image-level multi-label stratification based on presence of car, motorcycle, bus and truck, preserve negative images, and use seed 42. This is an internal split, not an official benchmark split. Reinspect metadata before generating manifests; if camera/sequence/temporal grouping is discovered, prefer group-aware assignment. Reconcile the config only in the separately approved manifest implementation; no manifests are authorized by this document update.

## 4. Notebook and implementation sequence

### Reviewed execution results (2026-12-05)

**Notebook 02 — full audit**
- 351,549 annotation rows; 110,000 unique annotated image IDs; 137,743 discovered image files.
- 110,000 annotated IDs resolved uniquely; zero unresolved IDs and zero image decode errors.
- 351,544 valid annotation rows; five invalid rows, all reason-coded zero_or_negative_area.
- No duplicate annotation rows in the supplied audit CSV.

**Notebook 03 — corrected mapping and conversion**
- 313,961 target annotations converted across 107,859 unique images.
- Five mapped rows rejected; 37,583 source rows explicitly ignored.
- Exact accounting: converted + rejected + ignored = 351,549 source rows.
- Converted target counts: car 233,494; motorcycle 1,837; bus 10,598; truck 68,032.
- All 11 source labels are represented. The four truck source labels include 8,709 work_van rows.
- Image paths are dataset-relative POSIX paths; no absolute paths or backslashes were found.
- Normalized values inspected were finite and within [0,1].
- Preprocessing summary includes SHA-256 checksums for source annotation, mapping configuration and generated outputs.

These results apply to the supplied Kaggle dataset snapshot. Keep full derived labels and ZIPs out of public GitHub.



| Order | Notebook / component | Purpose | Status |
|---|---|---|---|
| 01 | Dataset validation | Initial schema, class, image-reference and sampled visual checks | Executed and reviewed |
| 02 | Source inventory and full annotation audit | Full image resolution, decoding, dimensions, bounds, duplicate and invalid-row audit | Executed; output reviewed 2026-12-05 |
| 03 | Class mapping and annotation conversion | Load canonical mapping, re-audit prerequisites, convert valid mapped boxes and export row-accounting diagnostics | Corrected; final guard assertions executed and latest output reviewed 2026-12-05 |
| 04 | Metadata review and deterministic split manifests | Inspect README/CSV metadata and official split references before internal splitting | Executed; output reviewed 2026-12-05; blocked pending official split-semantics review; corrected blocker text in this PR |
| 05 | Visual QA and export | Compare source XYXY boxes with normalized XYWH round-trip overlays on a deterministic class-balanced sample | Executed; split-independent; sampled output and visual QA reviewed 2026-12-06 |

The detector environment smoke test and baseline training are separate later steps in TRAINING_PLAN.md.

## 5. Batch requirements and acceptance criteria

### Batch 1 — Source inventory and schema

- Inventory annotation files, image directories, metadata and documentation.
- Verify CSV header/schema, data types, duplicate rows, image ID normalization and image extensions.
- Record image dimension distribution.
- Export source_inventory.json and schema information.

**Acceptance:** actual source files and schema are enumerated; assumptions are separated from verified facts.

### Batch 2 — Full annotation integrity audit

- Resolve every annotated image ID to exactly one image path.
- Decode each referenced image and read its actual dimensions.
- Validate numeric fields and finite coordinates.
- Check positive box width/height and image bounds.
- Detect duplicate annotations and ambiguous image references.
- Assign stable reason codes to every invalid row.
- Preserve all source rows in diagnostics.

**Acceptance:** every source row is accounted for; no unresolved or ambiguous image IDs or decode failures remain. Known zero-area boxes remain visible as invalid diagnostics.

### Batch 3 — Approved class mapping

- Load the canonical versioned mapping configuration.
- Verify all observed source classes are represented.
- Define stable target IDs and canonical names.
- Report retained/ignored counts by source and target class.
- Fail on unknown labels.

**Acceptance:** mapping is complete, configuration-driven, deterministic and tested.

### Batch 4 — Annotation conversion

- Convert verified pixel XYXY boxes to normalized center XYWH.
- Keep the converter detector-neutral; do not assume a specific framework's label-file format.
- Convert only valid mapped rows.
- Preserve rejected mapped rows with reason codes.
- Preserve ignored rows in the mapping report and row-accounting totals.
- Keep source image IDs as strings and image paths relative to the dataset root.
- Never silently clip or repair source coordinates.
- Check normalized values for finiteness and [0,1] bounds with a small floating-point tolerance.

**Acceptance:** converted + rejected mapped + ignored rows equals source annotation rows; no unknown labels; no absolute runtime paths; checksums are exported.

### Batch 5 — Source metadata review and split manifests

Notebook 04 is implemented at notebooks/colab/04_mio_tcd_split_manifests.ipynb.

- Inspect every README file and all source CSV schemas, sample rows, row counts and SHA-256 checksums before assignment.
- Detect potential camera, sequence, video, clip, recording or group identifiers in CSV headers and explicit README references.
- If grouping candidates, explicit README grouping references or official train/test/validation split references are found, export the metadata evidence and stop before creating manifests; review the source semantics and update the contract first.
- If no explicit grouping key/reference is found, apply the versioned deterministic image-level SHA-256 assignment using the approved 80/10/10 ratios and seed.
- Include every uniquely resolved image with source annotations, including images with zero target-class objects; report those negative images explicitly.
- Ensure every image appears in exactly one partition and that image IDs and paths are unique.
- Report image/object counts by split and target class.
- Record source, mapping, policy and manifest checksums.

**Acceptance:** metadata review is captured; official train/test semantics and image membership are understood; any internal manifests are created only from an approved labelled pool and are deterministic/mutually exclusive; leakage limitations are explicit. The 2026-12-05 output ZIP, independently rechecked by Z.ai on 2026-12-06, shows no grouping columns/references but does show README split/submission references, so no manifests were generated. The reviewed package identifies `gt_train.csv` as labels for the 110,000-image training pool (351,549 rows) and reports no public ground truth for the 27,743-image test pool. The companion `your_result_train.csv` (220,360 rows) and `your_result_test.csv` (55,529 rows) are prediction-format templates, not labels. Notebook 04's blocker wording is corrected in this PR; rerun after merge. No internal split strategy is approved yet.

### Batch 6 — Visual QA and export

Notebook 05 is created at `notebooks/colab/05_mio_tcd_visual_qa.ipynb`.

- Run the shared full-corpus audit on the labelled `gt_train.csv` pool.
- Use the canonical mapping configuration; do not duplicate class decisions.
- Select a deterministic class-balanced sample of unique labelled images.
- Render source pixel XYXY boxes beside boxes reconstructed from normalized center XYWH.
- Assert round-trip coordinate agreement within tolerance.
- Export a contact sheet, per-image comparison PNGs, sample CSV, QA JSON and artifact checksums.
- This batch is split-independent and does not consume or create train/validation/holdout manifests.

**Acceptance:** all selected images decode; target-class coverage is reported; no unexplained geometry shifts or class mismatches appear; round-trip error is within tolerance; owner reviews the visuals. Z.ai reviewed the owner-provided Notebook 05 output ZIP on 2026-12-06: 12 images, 33 target objects, all four classes, maximum round-trip error approximately 1.1e-13 pixels, with the inspected visual evidence aligned. Batch 6 sampled QA is reviewed; it is not complete manual review of the corpus.

## 6. Expected artifacts

Keep full-corpus artifacts in temporary Colab storage or approved private storage, not public GitHub:
- source_inventory.json
- annotation_audit.csv
- invalid_annotations.csv
- audit_summary.json
- class_mapping_report.csv
- class_mapping.json
- annotations_normalized_xywh.csv
- target_annotation_rejections.csv
- preprocessing_summary.json
- split manifests (only after official split semantics are resolved in Notebook 04)
- visual QA contact sheet and per-image comparisons (Notebook 05)
- artifact_manifest.json

GitHub may store notebooks, source code, tests, approved configuration, documentation and small curated non-sensitive summaries. Never commit dataset images, original archives, full derived labels, weights, credentials or caches.

## 7. Testing strategy

- Unit tests for CSV parsing, image resolution, ambiguous IDs, class mapping, finite values, box validity and coordinate conversion.
- Boundary tests for image edges and mixed dimensions.
- Integration tests on small fixtures independent of the private/full dataset.
- Determinism tests for manifests.
- Negative tests for unknown classes, missing/ambiguous images, duplicate rows, non-finite coordinates and malformed boxes.
- Colab smoke execution before full-corpus processing.

Report each check as Passed, Failed, Blocked, Not executed or Not applicable. Do not claim full-corpus success from sample results.

## 8. Out of scope

- Model architecture selection or training.
- Hyperparameter tuning.
- mAP, precision/recall or detector benchmarking.
- Tracking, vehicle counting or congestion analytics.
- Dataset or weight redistribution.
- Application deployment.

## 9. Definition of done

P5.3 is complete only when:
- Source terms/provenance limitations are recorded.
- Full image-reference and annotation-bounds validation is complete and reviewed.
- Every source class has an approved mapping/ignore rule.
- Invalid rows are reported and handled explicitly.
- Conversion and accounting checks pass.
- Source metadata is inspected and deterministic manifests are generated.
- Visual QA is reviewed and accepted.
- Reports and checksums are exported.
- Documentation and implementation PR pass review.

No detector training is authorized by this plan.


## Notebook 06 closure and split decision handoff — 2026-12-08

Notebook 06 is completed and closed PASS. Its exact membership audit matched all 110,000 unique labelled IDs to 110,000 files in the expected training image directory (zero missing, unexpected, duplicate or case-fold-collision stems). The audit read zero image bytes. This proves filename membership, not group-aware separation or absence of visual near-duplicates.

For subsequent manifest implementation, the selected internal policy is 80/10/10 (88,000/11,000/11,000), deterministic image-level multi-label stratification based on presence of the four target classes, preserving negative images, with seed 42. If camera/sequence/temporal grouping metadata is discovered, prefer group-aware splitting. The separate 27,743-image official test pool remains untouched. No manifests have been generated. The existing split-policy JSON is still hash-based and must be reconciled during the separately approved manifest implementation; this documentation update does not change configuration or generate data artifacts.
