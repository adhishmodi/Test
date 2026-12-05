# P5 — Dataset Research

| Field | Value |
|---|---|
| Project | Intelligent Traffic Monitoring System |
| Active dataset | MIO-TCD Localization |
| Dataset host | Kaggle |
| Execution environment | Google Colab |
| Status | Notebook 04 executed; split-manifest generation blocked pending official split-semantics review; Notebook 05 created, execution pending |
| Last updated | 2026-12-05 |

## 1. Dataset requirements

The project targets urban-road vehicle detection for four application categories: car, motorcycle, bus and truck. The selected data must support object-detection annotations, reproducible splits, image integrity checks and documented usage terms.

## 2. Active dataset — MIO-TCD Localization

**Owner decision:** MIO-TCD Localization replaced BDD100K as the active dataset on 2026-12-02.

Kaggle source: [jimenavargasvega/mio-tcd-localization-para-entrenar](https://www.kaggle.com/datasets/jimenavargasvega/mio-tcd-localization-para-entrenar)

Notebook 01 inspected MIO-TCD-Localization/gt_train.csv and its output ZIP was reviewed on 2026-12-03:
- 351,549 annotation rows.
- 110,000 unique annotated image IDs.
- 137,743 image files discovered.
- 0 missing or ambiguous annotated image IDs.
- 5 zero-area boxes.
- 1,000 sampled image dimension/decode checks with 0 sample issues.
- 12 visual previews.
- 11 observed source labels.

The sample dimension audit is not a full-corpus audit. Notebook 02 was subsequently executed and its full-corpus output ZIP reviewed on 2026-12-05: 351,549 rows; 110,000/110,000 annotated IDs resolved; 137,743 images discovered; zero decode errors; 351,544 valid rows and five zero-area invalid rows.

## 3. Approved class taxonomy

The project mapping is versioned in configs/data/mio_tcd_class_mapping.json:
- car → car
- motorcycle → motorcycle
- bus → bus
- pickup_truck, articulated_truck, single_unit_truck and work_van → truck
- motorized_vehicle, pedestrian, non-motorized_vehicle and bicycle → explicit ignore

All 11 observed source labels must be accounted for. The first Notebook 03 run ignored work_van and is superseded. The corrected Notebook 03 loads the canonical configuration and maps work_van to truck. Its 2026-12-05 output was reviewed: 313,961 converted target objects, five rejected mapped rows, 37,583 ignored rows, with exact source-row accounting.

## 4. Coordinate and integrity status

The current audit utility records pixel_xyxy_exclusive as the operational coordinate mode. The upstream loader/source implementation has not yet been independently inspected, so this convention must not be described as independently confirmed by the original dataset loader.

Full-corpus image resolution, decode, finite-coordinate, positive-area, bounds and duplicate checks were executed and reviewed in Notebook 02 on 2026-12-05. The supplied audit recorded zero unresolved IDs and zero decode errors; five zero-area rows were preserved as invalid diagnostics.

## 5. Splits and leakage

The versioned internal policy uses deterministic image-level hashing with 80/10/10 train/validation/holdout ratios and seed mio-tcd-p5-3-v1. It is not an official benchmark split. Camera/sequence/temporal grouping has not yet been established.

Notebook 04 is now documented and created. At runtime it inspects README.txt and all source CSV schemas before assigning splits. If potential grouping identifiers, explicit README grouping references, or README references to official/train/test/validation splits are found, it stops and exports a metadata report for review. Only when those metadata gates pass does it apply the approved deterministic image-level policy and record the remaining related-frame leakage limitation. Notebook 04 has not yet been executed; the metadata result is therefore not yet established.

## 6. License and provenance

The official MIO-TCD dataset page was reviewed on 2026-12-03 and states CC BY-NC-SA 4.0. It requests citation of Luo et al., “MIO-TCD: A new benchmark dataset for vehicle classification and localization” (2018).

- Official page: https://tcd.miovision.com/challenge/dataset.html
- Paper DOI: https://doi.org/10.1109/TIP.2018.2848705
- Kaggle mirror terms remain independently unverified.

Do not redistribute source images, archives, full derived labels or trained weights until the applicable terms are confirmed. Dataset licensing and software/model licensing are separate checks.

## 7. Data handling

Keep MIO-TCD on Kaggle and download it to temporary Colab storage. GitHub stores code, notebooks, tests, configuration and reviewed documentation. Do not commit dataset files, raw media, full derived labels, model weights, checkpoints, credentials or caches. Google Drive is not required by the active workflow.

## 8. Historical BDD100K research

BDD100K was researched and previously selected in November 2026. The owner replaced it with MIO-TCD Localization on 2026-12-02. BDD100K-specific category IDs, licensing assumptions, annotation schema and split recommendations are historical and must not be applied to MIO-TCD.

## 9. Model implications

YOLOX-S remains the approved initial detector baseline direction from ADR-024, but its exact checkpoint, package compatibility and license must be revalidated for this dataset and Colab environment. Do not start the detector smoke test or training until the data audit, conversion, split and license gates are passed.

No detector training or evaluation has been completed.
