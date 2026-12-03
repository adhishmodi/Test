# P5 — Dataset Research

| Field | Value |
|---|---|
| Project | Intelligent Traffic Monitoring System |
| Active dataset | MIO-TCD Localization |
| Dataset host | Kaggle |
| Execution environment | Google Colab |
| Status | Owner-selected dataset; technical and licensing validation pending |
| Last updated | 2026-12-03 |

## 1. Project dataset requirements

The project targets urban-road vehicle detection for four application categories:
- Car
- Motorcycle
- Bus
- Truck

The selected dataset must support defensible object-detection annotations, reproducible training/validation/evaluation splits, image integrity checks and usage terms compatible with the intended portfolio and public demonstration.

## 2. Active dataset — MIO-TCD Localization

**Owner decision:** MIO-TCD Localization replaces BDD100K as the active dataset for this project.

Kaggle source: [jimenavargasvega/mio-tcd-localization-para-entrenar](https://www.kaggle.com/datasets/jimenavargasvega/mio-tcd-localization-para-entrenar)

The existing repository notebook points to a directory named `MIO-TCD-Localization` and reads `gt_train.csv` using the expected fields `image_id`, `class`, `xmin`, `ymin`, `xmax`, `ymax`. This is an observation about the existing notebook, not a completed audit of the source file.

### 2.1 What remains unverified

The following must be confirmed using the actual downloaded dataset and its original documentation:
- Dataset license and exact usage/redistribution terms.
- Exact source class names and class/object counts.
- Whether source categories map cleanly to car, motorcycle, bus and truck.
- Annotation coordinate convention, units and image-size assumptions.
- CSV header, row validity and duplicate handling.
- Image formats, dimensions, missing files and corrupt images.
- Official train/validation/test split definitions and any sequence/video grouping.
- Whether the dataset contains only the files expected by the existing inspection notebook.

Do not reuse BDD100K class IDs, label schema, licensing assumptions or split policy for MIO-TCD.

### 2.2 Validation procedure

Run [the Colab dataset-validation notebook](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/01_mio_tcd_dataset_validation.ipynb).

It downloads the dataset from Kaggle into ephemeral Colab storage, inspects files and annotations, checks image references and malformed boxes, performs a bounded image-dimension audit, renders sample annotations and exports a report. It does not train a model or resolve license/class/split questions automatically.

### 2.3 Data handling

- Keep the original dataset on Kaggle.
- Download into Colab `/content` only when needed.
- Do not upload raw images, annotations, archives or model checkpoints to GitHub.
- Do not require Google Drive for the initial validation.
- Colab runtime resets discard temporary data; re-download when necessary.
- Store only code, documentation and carefully reviewed summary artifacts in GitHub.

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

- [ ] Dataset downloaded successfully in Colab.
- [ ] Source documentation and license/terms reviewed.
- [ ] Annotation schema and coordinate semantics verified.
- [ ] Actual source classes and counts measured.
- [ ] Image references, decoding and bounding boxes validated.
- [ ] Annotation overlays visually reviewed.
- [ ] Split definitions and leakage risks understood.
- [ ] Four-class mapping approved.
- [ ] Deterministic preprocessing/split plan approved.

**Current status:** MIO-TCD Localization is the owner-selected active dataset. Validation is pending execution of the Colab notebook; no training metrics exist.
