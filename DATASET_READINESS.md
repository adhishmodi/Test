# P5.1–P5.3 — MIO-TCD Dataset Readiness

| Field | Value |
|---|---|
| Project | Intelligent Traffic Monitoring System |
| Active dataset | MIO-TCD Localization |
| Kaggle source | [jimenavargasvega/mio-tcd-localization-para-entrenar](https://www.kaggle.com/datasets/jimenavargasvega/mio-tcd-localization-para-entrenar) |
| Dataset host | Kaggle |
| Execution environment | Google Colab |
| Status | Notebooks 01–06 executed/reviewed; exact labelled-image membership audit passed 2026-12-08; internal split manifests not generated |
| Last reviewed | 2026-12-08 |

## 1. Dataset selection and source validation evidence

The project owner selected MIO-TCD Localization, replacing the historical BDD100K selection. Notebook 01 was executed in Colab and its output ZIP was reviewed on 2026-12-03.

The inspected annotation file is MIO-TCD-Localization/gt_train.csv. Its schema is image_id, class, xmin, ymin, xmax, ymax.

### 1.1 Notebook 01 results

| Check | Observed result |
|---|---:|
| Annotation rows | 351,549 |
| Unique annotated image IDs | 110,000 |
| Image files discovered | 137,743 |
| Missing/ambiguous annotated image IDs | 0 |
| Invalid/non-finite/zero-area boxes | 5 |
| Images in sampled dimension/decode audit | 1,000 |
| Issues in sampled audit | 0 |
| Visual annotation previews | 12 |
| Source classes | 11 |

The five known invalid rows are retained in the diagnostic CSV. Four have zero width and one has zero height. They must not be silently repaired.

| Image ID | Source class | xmin | ymin | xmax | ymax | Issue |
|---|---|---:|---:|---:|---:|---|
| 00039430 | car | 32 | 179 | 32 | 180 | Zero width |
| 00039439 | single_unit_truck | 7 | 265 | 7 | 269 | Zero width |
| 00041989 | car | 469 | 163 | 486 | 163 | Zero height |
| 00047717 | car | 269 | 36 | 269 | 50 | Zero width |
| 00066370 | pickup_truck | 64 | 62 | 64 | 71 | Zero width |

The sampled images include 720×480 and 342×228 dimensions. The 1,000-image sample does not establish full-corpus image integrity or annotation bounds.

### 1.2 Source class distribution

| Source class | Objects |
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
| **Total** | **351,549** |

## 2. Approved four-class mapping

The canonical configuration is configs/data/mio_tcd_class_mapping.json, version 1.0.0.

| Source label | Source count | Target |
|---|---:|---|
| car | 233,497 | car |
| motorcycle | 1,837 | motorcycle |
| bus | 10,598 | bus |
| pickup_truck | 44,283 | truck |
| articulated_truck | 9,301 | truck |
| single_unit_truck | 5,741 | truck |
| work_van | 8,709 | truck |
| motorized_vehicle | 25,845 | Ignore |
| pedestrian | 7,128 | Ignore |
| non-motorized_vehicle | 2,350 | Ignore |
| bicycle | 2,260 | Ignore |

Target IDs are car=0, motorcycle=1, bus=2 and truck=3. Ignored rows must remain accounted for in reports. No notebook may hardcode a different mapping.

For the observed source counts, 313,966 rows map to target classes before invalid-box rejection. Five known zero-area target rows imply 313,961 expected converted objects if the source files are unchanged and the full audit finds no additional mapped-row issues. These are expected counts for cross-checking, not values to hardcode into the pipeline.

## 3. Notebook 02 — full source audit

Notebook 02 inventories source files and runs the shared full-corpus audit utility. It checks annotation parsing, unique image resolution, image decoding/dimensions, finite coordinates, positive box area, image bounds and duplicate annotations.

**Status:** executed and reviewed 2026-12-05. The supplied full-corpus audit ZIP records 351,549 rows, 110,000 unique annotated IDs, 137,743 image files, 110,000 uniquely resolved IDs, zero decode errors, 351,544 valid rows and five invalid zero-area boxes.

The audit uses the operational coordinate mode pixel_xyxy_exclusive, where the right/bottom coordinates are treated as exclusive bounds. The upstream loader/source implementation has not yet been independently inspected, so the official source-level coordinate semantics remain a limitation.

## 4. Notebook 03 — class mapping and conversion

The first Notebook 03 output ZIP was superseded. The corrected Notebook 03 now loads the canonical mapping JSON, maps work_van to truck, preserves source image IDs as strings, writes dataset-relative POSIX image paths, accounts for every source annotation and includes audit diagnostics/checksums.

**Corrected output reviewed 2026-12-05:**

- 313,961 target annotations converted across 107,859 images.
- 5 mapped target rows rejected for zero/negative area.
- 37,583 source rows explicitly ignored.
- Row accounting passed: 313,961 + 5 + 37,583 = 351,549.
- Target counts: car 233,494; motorcycle 1,837; bus 10,598; truck 68,032.
- All 11 source classes were present, including 8,709 work_van rows mapped to truck.
- All inspected image paths were dataset-relative POSIX paths; no absolute paths or backslashes.
- All normalized values inspected were finite and within [0,1].

**Status:** corrected Notebook 03 and its final guard additions were executed; the latest output ZIP was reviewed on 2026-12-05. The assertions for relative paths, normalized values and complete source-class coverage passed. These results apply to the supplied Kaggle dataset snapshot. Split and visual-QA gates remain.

## 5. Split and leakage policy

The earlier `configs/data/mio_tcd_split_policy.json` (version 1.0.0) records a deterministic image-level hash assignment with seed `mio-tcd-p5-3-v1`; it is now historical and does not reflect the owner's selected policy for the next manifest implementation. The selected policy is 80% train, 10% validation and 10% internal test, using deterministic image-level multi-label stratification by presence of the four target classes, preserving negative images, with seed 42. If camera/sequence/temporal grouping information is discovered before manifest generation, prefer group-aware splitting. This is not an official benchmark split. The configuration file will be reconciled only during the separately approved manifest implementation.

Notebook 04's output ZIP was reviewed on 2026-12-05 and independently rechecked by Z.ai on 2026-12-06. The report inspected `README.txt`, `gt_train.csv`, `your_result_train.csv` and `your_result_test.csv`, including hashes, headers, row counts and sample rows. It found no grouping-column candidates and no explicit README camera/sequence/grouping mentions. The README references predefined train/test pools and submission files, so the metadata gate correctly generated no manifests. The reviewed package evidence indicates that `gt_train.csv` contains ground-truth annotations for the 110,000-image labelled training pool (351,549 annotation rows); the 27,743-image test pool has no public ground truth in the inspected package. `your_result_train.csv` (220,360 rows) and `your_result_test.csv` (55,529 rows) are prediction-format templates with confidence/class fields, not ground-truth labels. Notebook 04 correctly generated no manifests because the package's predefined train/test pools and submission-template semantics required review. The exact membership relationship for all 110,000 labelled IDs was subsequently verified in Notebook 06 on 2026-12-08. Do not use the result templates as labels. The owner has selected an internal 80/10/10 multi-label stratified policy for future manifests; manifest generation and reconciliation of the existing policy JSON remain separately approved implementation tasks.

## 6. Notebook 05 — visual QA and export

Notebook 05 at `notebooks/colab/05_mio_tcd_visual_qa.ipynb` was executed and its output ZIP independently reviewed by Z.ai on 2026-12-06. Both artifact manifests passed SHA-256 and byte-size verification. The QA report's 12 sampled images and 33 target objects reconcile with the sample CSV; all four target classes are represented. The maximum XYXY↔XYWH reconstruction error was approximately 1.1e-13 pixels, and the inspected contact sheet/comparison images showed aligned boxes and correct labels. Notebook 05 is split-independent and does not consume or create split manifests. This is sampled visual QA, not a full manual review of the corpus or detector evaluation.

## 7. License and provenance

The official MIO-TCD dataset page was reviewed on 2026-12-03 and states CC BY-NC-SA 4.0, with a citation request for Luo et al., “MIO-TCD: A new benchmark dataset for vehicle classification and localization” (2018).

- Official dataset page: https://tcd.miovision.com/challenge/dataset.html
- Paper DOI: https://doi.org/10.1109/TIP.2018.2848705
- The Kaggle mirror's independent terms have not been verified.
- Do not redistribute source images, source archives, full derived labels or trained weights until the applicable terms for each artifact are confirmed.

This project record is not legal advice.

## 8. Data handling

- Keep the original dataset on Kaggle.
- Download into temporary Colab storage under /content.
- No Google Drive dependency is required.
- Colab runtime resets may require another download.
- Keep datasets, raw images, full derived annotation files, archives, model weights, credentials and caches out of public GitHub.
- Store notebook source, utilities, configs, tests and reviewed documentation in GitHub.

## 9. Readiness gates

| Gate | Status |
|---|---|
| Dataset selection and Kaggle source | Complete |
| Notebook 01 validation | Executed and reviewed |
| Source class counts | Recorded |
| Official MIO-TCD license page | Reviewed; Kaggle mirror terms pending |
| Operational coordinate convention | Recorded; upstream loader confirmation pending |
| Full-corpus annotation/image audit | Executed and reviewed 2026-12-05 |
| Approved class mapping | Complete and versioned |
| Corrected class conversion | Executed and reviewed 2026-12-05 |
| Source metadata and grouping inspection | Executed/reviewed; no grouping fields found; README split references require resolution |
| Deterministic split manifests | Blocked; none generated pending official pool membership and label-semantics decision |
| Visual QA | Notebook 05 executed; sampled output reviewed 2026-12-06 |
| Model training authorization | Not granted by this data-readiness record |

No detector training or model evaluation has been completed.


## 10. Notebook 06 membership result and final status — 2026-12-08

The exact labelled-image membership audit was completed in Notebook 06 and independently reviewed by Z.ai. It compared the 110,000 unique IDs in the labelled annotation pool against 110,000 files in the expected training image directory:

| Check | Result |
|---|---:|
| Unique labelled IDs | 110,000 |
| Expected training image files | 110,000 |
| Missing IDs | 0 |
| Unexpected file stems | 0 |
| Duplicate stems | 0 |
| Case-insensitive collisions | 0 |
| Exact set equality | PASS |
| Image bytes read by membership audit | 0 |

This verifies filename membership only. It does not verify image decoding, group/sequence leakage, near-duplicate leakage or split quality. No split manifests were created.

Notebook 06 is **COMPLETED / CLOSED (PASS)**. Its environment, dependency, source provenance, architecture and synthetic forward stages passed in the fresh 2026-12-08 Colab run. The YOLOX-S checkpoint remains blocked pending separate weight-license clarification; no checkpoint was downloaded. No real-data batch or training was performed.

### Selected internal split policy for future manifest implementation

The selected planning policy is 80% train (88,000), 10% validation (11,000) and 10% internal test (11,000), split by image using deterministic multi-label stratification based on presence of car, motorcycle, bus and truck; retain negative images; seed 42. Keep the separate 27,743-image official test pool untouched. If camera/sequence/temporal grouping metadata is found before manifest generation, prefer group-aware splitting. This is an internal project split, not an official benchmark split. Manifest generation remains a separately approved task. The existing `configs/data/mio_tcd_split_policy.json` currently describes a different hash-based assignment; reconcile that configuration only within the approved manifest-implementation work, not in this documentation-only update.
