# P5 — Dataset Research

| Field | Value |
|---|---|
| Project | Intelligent Traffic Monitoring System |
| Active dataset | MIO-TCD Localization |
| Dataset host | Kaggle |
| Execution environment | Google Colab |
| Status | P5.3 decisions recorded; full source audit awaiting Colab execution |
| Last updated | 2026-12-03 |

## 1. Project dataset requirements

The project targets urban-road vehicle detection for four application categories:
- Car
- Motorcycle
- Bus
- Truck

The selected dataset must support defensible object-detection annotations, reproducible training/validation/evaluation splits, image integrity checks and usage terms compatible with the intended portfolio and public demonstration.

## 2. Active dataset — MIO-TCD Localization

**Owner decision:** MIO-TCD Localization replaces BDD100K as the active dataset.

Kaggle source: [jimenavargasvega/mio-tcd-localization-para-entrenar](https://www.kaggle.com/datasets/jimenavargasvega/mio-tcd-localization-para-entrenar)

The executed Colab notebook inspected `MIO-TCD-Localization/gt_train.csv`. The owner supplied the generated ZIP on 2026-12-03; its summary artifacts were reviewed and are documented in [DATASET_READINESS.md](DATASET_READINESS.md).

### 2.1 Observed validation results

- 351,549 annotation rows.
- 110,000 unique annotated image IDs.
- 137,743 image files discovered by the notebook.
- 0 missing or ambiguous annotated image IDs.
- 5 invalid/zero-area boxes; all five have zero width or zero height.
- 1,000 images in the dimension/decode sample, with 0 reported sample issues.
- 12 annotated preview images generated.
- 11 observed source classes.

The 1,000-image check is a sample, not a full dataset image audit. The source includes at least two sampled image sizes (720×480 and 342×228). The report's aggregate coordinate maxima do not prove that every annotation is within its corresponding image bounds. A complete annotation-to-image dimension join is required.

### 2.2 Actual source taxonomy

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

The approved mapping is stored in `configs/data/mio_tcd_class_mapping.json`: work vans join trucks; generic `motorized_vehicle`, pedestrians, bicycles and non-motorized vehicles are explicitly ignored. Ignored classes remain accounted for in reports.

### 2.3 Still unverified

- Kaggle mirror's independent terms (official MIO-TCD page states CC BY-NC-SA 4.0).
- Official loader source cross-check for coordinate boundary semantics (operational pixel-XYXY-exclusive convention is recorded from the existing validator).
- Full-corpus image dimensions and annotation bounds (P5.3 audit implemented; execution pending).
- Official validation/test split definitions and camera/sequence grouping (not established; internal 80/10/10 image-level policy recorded with leakage caveat).

Do not reuse BDD100K class IDs, label schema, licensing assumptions or split policy for MIO-TCD.

### 2.4 Data handling

- Keep the original dataset on Kaggle.
- Download into Colab `/content` only when needed.
- Do not upload raw images, annotations, archives or model checkpoints to GitHub.
- Do not require Google Drive for the current workflow.
- Colab runtime resets discard temporary data; re-download when necessary.
- Store only code, documentation and carefully reviewed summary artifacts in GitHub.
- Keep the validation ZIP and any full-dataset derived labels out of Git unless a separate, license-aware artifact policy is approved.

## 3. Historical research — BDD100K

BDD100K was researched and previously selected in November 2026. The owner later replaced it with MIO-TCD Localization on 2026-12-02. BDD100K-specific category IDs, license interpretation, package checksums, annotation schema and split recommendations are historical and must not be applied to the active MIO-TCD dataset without a separate decision.

## 4. Model implications

YOLOX-S was previously considered as the initial detector candidate. It is not yet confirmed as the final detector for MIO-TCD. Revalidate:
- Exact training implementation and package version.
- MIO-TCD annotation conversion and class ordering.
- Checkpoint provenance and separate model/pretrained-data terms.
- Colab runtime and GPU compatibility.
- Pilot memory, speed and validation behavior.

No detector training or evaluation has been completed.

## 5. Dataset acceptance gates

- [x] Dataset downloaded and validation notebook executed in Colab.
- [ ] Source documentation and license/terms reviewed.
- [ ] Annotation schema and coordinate semantics verified.
- [x] Actual source classes and counts measured.
- [x] Annotated image IDs resolve in the notebook audit.
- [ ] Full annotation-to-image bounds audit completed.
- [x] Sampled image decoding/dimensions checked.
- [x] Annotation preview generated and reviewed as a spot-check.
- [ ] Split definitions and leakage risks understood.
- [ ] Four-class mapping approved.
- [ ] Deterministic preprocessing/split plan approved.

**Current status:** The initial technical validation run is complete and its findings are recorded. License, coordinate semantics, full bounds, split policy and class mapping remain gates before training.
