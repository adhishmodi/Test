# P5.1 / P5.2 — MIO-TCD Dataset Readiness

| Field | Value |
|---|---|
| Project | Intelligent Traffic Monitoring System |
| Active dataset | MIO-TCD Localization |
| Kaggle source | [jimenavargasvega/mio-tcd-localization-para-entrenar](https://www.kaggle.com/datasets/jimenavargasvega/mio-tcd-localization-para-entrenar) |
| Dataset host | Kaggle |
| Validation environment | Google Colab |
| Status | **Pending owner execution of the validation notebook** |
| Last documented update | 2026-12-03 |

## 1. Owner decision and known evidence

The project owner selected MIO-TCD Localization as the active dataset, replacing BDD100K.

The existing Kaggle inspection notebook references a directory named `MIO-TCD-Localization` and reads `gt_train.csv` with six expected fields: `image_id`, `class`, `xmin`, `ymin`, `xmax`, `ymax`. This records the existing notebook's interpretation; it is not proof that the CSV header, field semantics, taxonomy or coordinate convention have been validated.

The dataset is already available in the owner's Kaggle account. The project workflow downloads it directly from Kaggle into temporary Colab storage. It is not to be committed to GitHub or copied to Google Drive.

## 2. Validation notebook

[Open 01 — MIO-TCD dataset validation in Colab](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/01_mio_tcd_dataset_validation.ipynb)

The notebook is expected to:
- Download the Kaggle dataset using credentials stored in Colab Secrets.
- Inspect extracted folders, files, README and CSV files.
- Detect/verify the annotation header and expected six-field structure.
- Report actual source class names and counts.
- Check malformed/non-finite/zero-area boxes.
- Resolve annotation image IDs against discovered image files.
- Check decoding and coordinate bounds on a documented sample.
- Render sample images with their original boxes and labels.
- Export a validation summary, CSV diagnostics, preview image and Markdown report.

The notebook does not train a model and does not decide the final class mapping or split policy.

## 3. Colab credential and storage requirements

Create these entries in Colab Secrets and enable notebook access:
- `KAGGLE_USERNAME`
- `KAGGLE_KEY`

Do not paste API credentials into cells, commit them, print them or include them in notebook outputs. Accept any dataset access conditions on Kaggle before downloading.

Dataset files are stored under `/content/datasets` for the active runtime only. Colab storage is ephemeral; a reset requires another download. No Google Drive mount is required for this validation step.

## 4. Readiness checklist

| Check | Status | Evidence required |
|---|---|---|
| Owner selected MIO-TCD Localization | Done | Project decision |
| Kaggle dataset source identified | Done | Kaggle slug recorded above |
| Existing notebook references `gt_train.csv` | Observed, not independently validated | Existing Kaggle notebook |
| Dataset download from Colab | Pending | Successful notebook execution |
| Dataset README and structure inspected | Pending | Notebook output |
| Actual annotation schema/header verified | Pending | Notebook output |
| Actual class taxonomy/counts measured | Pending | `class_distribution.csv` |
| Image references resolve | Pending | `missing_image_ids.csv` |
| Box validity checked | Pending | `invalid_annotations.csv` |
| Image decoding / dimensions checked | Pending | Sample audit CSVs |
| Visual annotation spot-check reviewed | Pending | `annotation_preview.png` |
| Coordinate convention verified from source documentation | Pending | Source documentation review |
| Dataset license and usage terms reviewed | Pending — blocking | Original dataset terms and source documentation |
| Official split semantics and leakage risk reviewed | Pending — blocking | Dataset documentation/metadata |
| Four-class mapping approved | Pending — blocking | Actual taxonomy and project requirement comparison |
| Detector data-format compatibility verified | Pending | Converter tests and model smoke test |

## 5. License and usage gate

**License status: NOT VERIFIED.** Do not infer dataset usage or redistribution rights from the Kaggle listing alone or from the fact that the owner can download it.

Before model training or publication:
1. Locate the dataset's original license/terms and any terms shown on its Kaggle page.
2. Record the exact license name, source URL, version/date and restrictions.
3. Determine whether educational/research use, derived artifacts, trained weights, public hosting and commercial use are permitted.
4. If terms are missing or ambiguous, pause and seek clarification from the dataset rights holder.
5. Do not redistribute source images, annotations or weights until their applicable terms are confirmed.

This project record is not legal advice.

## 6. Class mapping gate

The project target categories are car, motorcycle, bus and truck. The source taxonomy is not yet verified. Do not create class IDs, merge source categories, or silently discard other categories before inspecting the actual class names and counts.

After validation, prepare a mapping table with:
- Exact source label.
- Source object count.
- Project target class (or explicit ignore/other handling).
- Rationale and owner approval.
- Stable integer ID used by the training configuration.

## 7. Split and leakage gate

Do not assume `gt_train.csv` represents the only split or that other split files have any particular meaning. Inspect all dataset documentation and split/sequence metadata. Determine whether image IDs are independent images or frames from videos. Keep related frames/sequences together when metadata supports grouping. Record fixed manifests and random seeds before training.

## 8. Exit criteria

P5.2 dataset validation is complete only after the notebook has been executed and its outputs reviewed, all blocking questions above have evidence-backed resolutions, and the owner approves the class mapping and split policy.

**Current conclusion:** Dataset source is identified and a Colab validation notebook is prepared. Dataset integrity, license, class mapping, coordinate semantics and split policy remain unverified. No model training is authorized by this readiness record.
