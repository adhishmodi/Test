# P5.1 / P5.2 — MIO-TCD Dataset Readiness

| Field | Value |
|---|---|
| Project | Intelligent Traffic Monitoring System |
| Active dataset | MIO-TCD Localization |
| Kaggle source | [jimenavargasvega/mio-tcd-localization-para-entrenar](https://www.kaggle.com/datasets/jimenavargasvega/mio-tcd-localization-para-entrenar) |
| Dataset host | Kaggle |
| Validation environment | Google Colab |
| Status | **P5.2 evidence captured; P5.3 implementation underway** |
| Validation run | 2026-12-03 |
| Evidence package | `mio_tcd_validation_outputs.zip` (reviewed; summary artifacts only, not committed) |

## 1. Owner decision and validation evidence

The project owner selected MIO-TCD Localization as the active dataset, replacing BDD100K.

The owner executed [01 — MIO-TCD dataset validation in Colab](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/01_mio_tcd_dataset_validation.ipynb) and supplied its output ZIP. The report identifies `MIO-TCD-Localization/gt_train.csv` as the inspected annotation file.

### 1.1 Dataset-level results

| Check | Observed result | Interpretation |
|---|---:|---|
| Annotation rows | 351,549 | Rows inspected in `gt_train.csv` |
| Unique annotated image IDs | 110,000 | IDs represented in the annotation CSV |
| Image files discovered | 137,743 | Files found by the notebook's discovery logic |
| Missing/ambiguous annotated image IDs | 0 | All annotated IDs resolved under that logic |
| Invalid/non-finite/zero-area boxes | 5 | All five recorded rows have zero width or zero height |
| Image dimension/decode audit | 1,000 images | Sample only, not a full-corpus audit |
| Issues in sampled dimension/decode audit | 0 | No sampled image failed the recorded check |
| Visual annotation previews | 12 images | Generated as a spot-check, not a full annotation review |

The five invalid rows are retained in the diagnostic CSV and must be excluded or explicitly handled by preprocessing. They must not be silently repaired:

| Image ID | Source class | xmin | ymin | xmax | ymax | Issue |
|---|---|---:|---:|---:|---:|---|
| 00039430 | car | 32 | 179 | 32 | 180 | Zero width |
| 00039439 | single_unit_truck | 7 | 265 | 7 | 269 | Zero width |
| 00041989 | car | 469 | 163 | 486 | 163 | Zero height |
| 00047717 | car | 269 | 36 | 269 | 50 | Zero width |
| 00066370 | pickup_truck | 64 | 62 | 64 | 71 | Zero width |

The sampled image audit contains both 720×480 and 342×228 images. The aggregate bounding-box maxima are x=719 and y=479. Because the report does not establish the dimensions corresponding to every annotation row, this is **not** proof that all boxes are within their respective image bounds. A full annotation-to-image bounds audit is required before conversion.

### 1.2 Actual source class distribution

| Source class | Object count |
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

The report confirms 11 observed source labels. The approved project mapping is recorded in `configs/data/mio_tcd_class_mapping.json`.

## 2. Evidence artifacts reviewed

The ZIP contained:
- `validation_report.md`
- `validation_summary.json`
- `class_distribution.csv`
- `invalid_annotations.csv`
- `missing_image_ids.csv`
- `bounding_box_statistics.csv`
- `sampled_image_dimensions.csv`
- `sampled_dimension_issues.csv`
- `annotation_preview.png`

The preview contains 12 image overlays. It is useful for spot-checking, but cannot establish dataset-wide annotation correctness. The sampled dimension report covers 1,000 images only.

## 3. Colab credential and storage requirements

Create these entries in Colab Secrets and enable notebook access:
- `KAGGLE_USERNAME`
- `KAGGLE_KEY`

Do not paste API credentials into cells, commit them, print them or include them in notebook outputs. Accept any dataset access conditions on Kaggle before downloading.

Dataset files are stored under `/content/datasets` for the active runtime only. Colab storage is ephemeral; a reset requires another download. No Google Drive mount is required for this workflow.

## 4. Readiness checklist

| Check | Status | Evidence / next action |
|---|---|---|
| Owner selected MIO-TCD Localization | Done | Owner decision |
| Kaggle source identified | Done | Dataset slug recorded above |
| Validation notebook executed | Done | Owner-provided ZIP |
| Annotation rows and unique image IDs counted | Done | Validation summary |
| Actual source taxonomy and counts captured | Done | 11 labels in `class_distribution.csv` |
| Annotated image IDs resolve | Passed in notebook audit | 0 missing/ambiguous IDs |
| Invalid boxes identified | Done; 5 exceptions | Diagnostic rows listed above |
| Image decoding/dimensions | Sample passed | 1,000-image sample; not full corpus |
| Visual annotation spot-check | Generated | 12 overlays; broader review still useful |
| Full annotation-to-image coordinate bounds | Pending | Join all annotation IDs to actual dimensions |
| Coordinate convention | Operational mode recorded; source loader cross-check pending | Existing notebook uses pixel XYXY, positive extents and right/bottom bounds at image dimensions |
| Official dataset terms | Identified as CC BY-NC-SA 4.0 | Kaggle mirror terms still need separate verification |
| Split/leakage policy | Internal split policy documented; metadata inspection pending | No official val/test or sequence grouping established |
| Four-class mapping | Approved | Versioned config defines all 11 source labels |
| Preprocessing format and converter tests | Pending | P5.3 |
| Detector compatibility verified | Pending | Later model smoke test |

## 5. License and usage terms

**Official source terms identified:** the MIO-TCD official dataset page states CC BY-NC-SA 4.0 and requests citation of the 2018 paper. This supports non-commercial academic/portfolio processing with attribution and share-alike obligations. The Kaggle mirror's independent terms have not yet been verified; do not redistribute source images, archives, full derived labels or trained weights until rights for those artifacts are confirmed.

Before training or publication:
1. Locate the dataset's original license/terms and any terms shown on its Kaggle page.
2. Record the exact license name, source URL, version/date and restrictions.
3. Determine whether educational/research use, derived artifacts, trained weights, public hosting and commercial use are permitted.
4. If terms are missing or ambiguous, pause and seek clarification from the dataset rights holder.
5. Do not redistribute source images, annotations or weights until their applicable terms are confirmed.

This project record is not legal advice.

## 6. Approved project class mapping

The project target categories remain car, motorcycle, bus and truck. The mapping is approved and versioned in `configs/data/mio_tcd_class_mapping.json`.

P5.3 must not silently:
- Map generic `motorized_vehicle` to one target class.
- Decide whether `work_van` belongs in truck.
- Drop or merge any source class without a documented rule.
- Change label IDs between training, validation and inference.

Truck includes pickup trucks, articulated trucks, single-unit trucks and work vans. Generic `motorized_vehicle`, pedestrians, bicycles and non-motorized vehicles are explicitly ignored because they do not map reliably to the four target classes. All ignored counts remain reported.

## 7. Split and leakage policy

Only `gt_train.csv` was established in the validation run. No official validation/test split or sequence/camera metadata has been established. P5.3 adopts a deterministic 80/10/10 image-level split of the labelled pool for internal train/validation/holdout only; it is not an official benchmark split and may not prevent sequence leakage. Check all source metadata before generating manifests.

Inspect source documentation and metadata. If sequence/camera/time grouping is available, keep related frames together. Record fixed manifests and seeds before any training.

## 8. P5.2 conclusion and exit status

The notebook execution and its technical outputs have been reviewed. Basic integrity checks are encouraging: zero unresolved annotated image IDs, and no decode/dimension issues in the 1,000-image sample. Five zero-area boxes were identified and must be handled explicitly.

P5.2 is **partially complete**: execution evidence is captured; the full annotation-to-image audit is now implemented in P5.3 and awaits Colab execution. The official loader coordinate convention and Kaggle mirror terms still need independent confirmation. The class mapping and internal split policy are documented. No model training, model evaluation or mAP measurement was performed. Model training is not authorized by this report.
