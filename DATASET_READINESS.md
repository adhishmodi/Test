# P5.1–P5.3 — MIO-TCD Dataset Readiness

| Field | Value |
|---|---|
| Project | Intelligent Traffic Monitoring System |
| Active dataset | MIO-TCD Localization |
| Kaggle source | [jimenavargasvega/mio-tcd-localization-para-entrenar](https://www.kaggle.com/datasets/jimenavargasvega/mio-tcd-localization-para-entrenar) |
| Dataset host | Kaggle |
| Execution environment | Google Colab |
| Status | P5.3 preprocessing implementation; Notebook 02 execution and corrected Notebook 03 review pending |
| Last reviewed | 2026-12-05 |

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

**Status:** notebook implemented; owner Colab execution/output review pending.

The audit uses the operational coordinate mode pixel_xyxy_exclusive, where the right/bottom coordinates are treated as exclusive bounds. The upstream loader/source implementation has not yet been independently inspected, so the official source-level coordinate semantics remain a limitation.

## 4. Notebook 03 — class mapping and conversion

The previous Notebook 03 output ZIP was reviewed. It is **not accepted** as the final preprocessing output because:

- The notebook ignored work_van, contradicting the approved configuration. This omitted 8,709 target objects.
- The generated CSV stored absolute Colab image paths, which are not portable between runtimes.
- The notebook contained duplicate image-indexing cells and did not consistently use the shared finite-value audit.

The corrected notebook must load the canonical mapping JSON, use stable source image IDs, write dataset-relative POSIX image paths, account for every source annotation as converted/rejected/ignored, and include audit diagnostics and checksums. It must fail on unknown source classes or unresolved/ambiguous images.

**Status:** correction in progress; previous output is superseded and must not be used for split generation or training.

## 5. Split and leakage policy

The current policy is configs/data/mio_tcd_split_policy.json, version 1.0.0:
- Internal split ratios: 80% train, 10% validation, 10% holdout.
- Deterministic image-level hash assignment.
- Seed: mio-tcd-p5-3-v1.
- This is not an official benchmark split.
- No camera/sequence grouping metadata has yet been established.

Before Notebook 04 is designed or created, inspect all source metadata and documentation for official split, camera, sequence or temporal grouping. If grouping metadata exists, the split must be group-aware. If it does not, retain the documented image-level leakage limitation. Do not generate manifests until Notebook 02 and corrected Notebook 03 outputs are reviewed.

## 6. License and provenance

The official MIO-TCD dataset page was reviewed on 2026-12-03 and states CC BY-NC-SA 4.0, with a citation request for Luo et al., “MIO-TCD: A new benchmark dataset for vehicle classification and localization” (2018).

- Official dataset page: https://tcd.miovision.com/challenge/dataset.html
- Paper DOI: https://doi.org/10.1109/TIP.2018.2848705
- The Kaggle mirror's independent terms have not been verified.
- Do not redistribute source images, source archives, full derived labels or trained weights until the applicable terms for each artifact are confirmed.

This project record is not legal advice.

## 7. Data handling

- Keep the original dataset on Kaggle.
- Download into temporary Colab storage under /content.
- No Google Drive dependency is required.
- Colab runtime resets may require another download.
- Keep datasets, raw images, full derived annotation files, archives, model weights, credentials and caches out of public GitHub.
- Store notebook source, utilities, configs, tests and reviewed documentation in GitHub.

## 8. Readiness gates

| Gate | Status |
|---|---|
| Dataset selection and Kaggle source | Complete |
| Notebook 01 validation | Executed and reviewed |
| Source class counts | Recorded |
| Official MIO-TCD license page | Reviewed; Kaggle mirror terms pending |
| Operational coordinate convention | Recorded; upstream loader confirmation pending |
| Full-corpus annotation/image audit | Notebook 02 implemented; execution pending |
| Approved class mapping | Complete and versioned |
| Corrected class conversion | Pending corrected Notebook 03 execution/review |
| Source metadata and grouping inspection | Pending |
| Deterministic split manifests | Not started |
| Visual QA | Pending |
| Model training authorization | Not granted by this data-readiness record |

No detector training or model evaluation has been completed.
