# P5 — Dataset Research

| Field | Value |
|---|---|
| Project | Intelligent Traffic Monitoring System |
| Active dataset | MIO-TCD Localization |
| Dataset host | Kaggle |
| Execution environment | Google Colab |
| Status | P5.3 preprocessing in progress |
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

The sample dimension audit is not a full-corpus audit. Notebook 02 implements the full annotation-to-image audit but has not yet been executed and reviewed by the owner.

## 3. Approved class taxonomy

The project mapping is versioned in configs/data/mio_tcd_class_mapping.json:
- car → car
- motorcycle → motorcycle
- bus → bus
- pickup_truck, articulated_truck, single_unit_truck and work_van → truck
- motorized_vehicle, pedestrian, non-motorized_vehicle and bicycle → explicit ignore

All 11 observed source labels must be accounted for. The earlier Notebook 03 run ignored work_van and is superseded; its outputs are not accepted. The corrected Notebook 03 must load the configuration rather than duplicate mapping logic.

## 4. Coordinate and integrity status

The current audit utility records pixel_xyxy_exclusive as the operational coordinate mode. The upstream loader/source implementation has not yet been independently inspected, so this convention must not be described as independently confirmed by the original dataset loader.

Full-corpus image resolution, decode, finite-coordinate, positive-area, bounds and duplicate checks are implemented in Notebook 02/shared audit utility. Colab execution and output review remain pending.

## 5. Splits and leakage

The versioned internal policy uses deterministic image-level hashing with 80/10/10 train/validation/holdout ratios and seed mio-tcd-p5-3-v1. It is not an official benchmark split. Camera/sequence/temporal grouping has not yet been established.

Before creating Notebook 04, inspect all source files, documentation and metadata. Prefer group-aware splitting if related-frame metadata exists. Otherwise use the approved image-level policy and clearly report its leakage limitation. Do not generate split manifests before the corrected Notebook 03 outputs and Notebook 02 audit are reviewed.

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
