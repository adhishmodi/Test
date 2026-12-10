# P5 — Dataset Research

| Field | Value |
|---|---|
| Project | Intelligent Traffic Monitoring System |
| Active dataset | MIO-TCD Localization |
| Dataset host | Kaggle |
| Execution environment | Google Colab |
| Status | Notebooks 04–05 executed/reviewed; split-manifest generation remains blocked pending official split-semantics and image-membership resolution |
| Last updated | 2026-12-06 |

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

The former deterministic hash policy is superseded by `configs/data/mio_tcd_split_policy.json` v2.0.0: 80/10/10 train/validation/internal-test, seed 42, deterministic image-level multi-label stratification over car, motorcycle, bus and truck presence, with negative images retained. PR #29 implements this policy; Colab generation and review remain pending. It is not an official benchmark split. Grouping metadata is rechecked by Notebook 04 before generation.

Notebook 04's output ZIP was reviewed on 2026-12-05 and independently rechecked by Z.ai on 2026-12-06. No grouping-column candidates or explicit README grouping mentions were found. README references to predefined train/test pools and submission files correctly triggered the metadata gate. The reviewed package indicates 110,000 labelled training images represented by `gt_train.csv` (351,549 annotation rows) and a 27,743-image test pool with no public ground truth in the inspected package. `your_result_train.csv` (220,360 rows) and `your_result_test.csv` (55,529 rows) are prediction-format templates, not labels. No manifests were generated in the original metadata-review run. PR #29 now implements the approved manifest workflow; a fresh Colab run and output review are pending. Do not use the templates as ground truth or create internal splits until official pool membership and image-file relationships are understood.

## 6. Notebook 05 — split-independent visual QA

Notebook 05 at `notebooks/colab/05_mio_tcd_visual_qa.ipynb` was executed and its output ZIP independently reviewed by Z.ai on 2026-12-06. The manifests passed checksum/size checks; 12 sampled images contained 33 target objects across all four target classes, and the maximum coordinate round-trip reconstruction error was approximately 1.1e-13 pixels. The inspected visual evidence showed aligned boxes. Notebook 05 is split-independent; this sampled QA is not a full manual corpus review or detector evaluation.

## 7. License and provenance

The official MIO-TCD dataset page was reviewed on 2026-12-03 and states CC BY-NC-SA 4.0. It requests citation of Luo et al., “MIO-TCD: A new benchmark dataset for vehicle classification and localization” (2018).

- Official page: https://tcd.miovision.com/challenge/dataset.html
- Paper DOI: https://doi.org/10.1109/TIP.2018.2848705
- Kaggle mirror terms remain independently unverified.

Do not redistribute source images, archives, full derived labels or trained weights until the applicable terms are confirmed. Dataset licensing and software/model licensing are separate checks.

## 8. Data handling

Keep MIO-TCD on Kaggle and download it to temporary Colab storage. GitHub stores code, notebooks, tests, configuration and reviewed documentation. Do not commit dataset files, raw media, full derived labels, model weights, checkpoints, credentials or caches. Google Drive is not required by the active workflow.

## 9. Historical BDD100K research

BDD100K was researched and previously selected in November 2026. The owner replaced it with MIO-TCD Localization on 2026-12-02. BDD100K-specific category IDs, licensing assumptions, annotation schema and split recommendations are historical and must not be applied to MIO-TCD.

## 10. Model implications

YOLOX-S remains the approved initial detector baseline direction from ADR-024, but its exact checkpoint, package compatibility and license must be revalidated for this dataset and Colab environment. Do not start the detector smoke test or training until the data audit, conversion, split and license gates are passed.

No detector training or evaluation has been completed.
