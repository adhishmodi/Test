# Intelligent Traffic Monitoring System

ML Project 2 — portfolio-grade computer-vision system for vehicle detection, tracking, traffic counting, density and congestion analysis.

## Start with the Colab notebook

[![Open MIO-TCD validation in Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/adhishmodi/Test/blob/main/notebooks/colab/01_mio_tcd_dataset_validation.ipynb)

**Current workflow:** Kaggle hosts the MIO-TCD Localization dataset → Google Colab executes notebooks → GitHub stores code, documentation and reviewed outputs.

### First execution

1. Open the notebook using the Colab badge above.
2. Add `KAGGLE_USERNAME` and `KAGGLE_KEY` to Colab Secrets and enable notebook access.
3. Accept any dataset access/usage conditions on the [Kaggle dataset page](https://www.kaggle.com/datasets/jimenavargasvega/mio-tcd-localization-para-entrenar).
4. Run the notebook from top to bottom.
5. Download `mio_tcd_validation_outputs.zip` from Colab and share it for review.

The first notebook validates the dataset only. It does not train a model. Do not upload the dataset, raw images, credentials or model weights to GitHub.

## Project documentation

- [Training plan](TRAINING_PLAN.md)
- [Dataset research](DATASET_RESEARCH.md)
- [Dataset readiness](DATASET_READINESS.md)
- [Model baseline research](MODEL_BASELINE.md)
- [Colab notebook index](notebooks/README.md)
- [Architecture decisions](DECISIONS.md)
- [AI collaboration rules](AI_COLLABORATION.md)
