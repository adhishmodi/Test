# Colab notebooks

All notebooks in this directory are designed to open directly from GitHub in Google Colab. Each notebook must include the standard Colab badge pointing to its `main`-branch path.

## Notebook sequence

| Notebook | Purpose | Status |
|---|---|---|
| [01 — MIO-TCD dataset validation](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/01_mio_tcd_dataset_validation.ipynb) | Download the Kaggle-hosted dataset into Colab, inspect annotations/images, export validation report | Executed; output reviewed 2026-12-03 |
| [02 — MIO-TCD annotation preprocessing](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/02_mio_tcd_annotation_preprocessing.ipynb) | Inventory source files and run the full image-reference/decode/bounds audit | Implemented; awaiting Colab execution |

## Workflow

- Kaggle is the dataset host.
- Colab is the notebook execution environment.
- GitHub stores notebook source, scripts and reviewed documentation.
- Do not commit datasets, raw media, credentials, weights or checkpoints.
- Colab runtime files are temporary unless explicitly copied to an approved persistent store.
- Add a Colab badge to every new notebook:

```markdown
[![Open in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/adhishmodi/Test/blob/main/path/to/notebook.ipynb)
```
