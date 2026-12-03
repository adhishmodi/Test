# Experiment artifact exporter and synchronization

The exporter in this directory is framework-independent and can be called from a Kaggle or Colab runtime once a real training/evaluation pipeline exists. The current P5 workflow uses **Kaggle as the dataset host and Google Colab as the execution environment**.

## 1. Colab execution workflow

1. Open the training/validation notebook from its GitHub **Open in Colab** badge.
2. Read credentials from Colab Secrets; never hardcode or print tokens.
3. Clone the repository into the Colab runtime (the notebook should pin the intended branch/commit).
4. Run training/evaluation and write artifacts to a runtime output directory.
5. Use the exporter only when actual metrics, training history and evaluated predictions exist.
6. Synchronize curated artifacts only after the Colab integration is tested.

The existing `sync_results.py` was initially implemented for Kaggle and currently writes to `experiments/kaggle_runs/run_NNN/`. Its default path and run naming are retained for backward compatibility. **Do not call it from Colab unchanged** until its token retrieval, remote destination and runtime behavior have been adapted and tested.

## 2. Standard experiment artifacts

A completed training/evaluation run may contain:
- `metrics.json`: actual measured detector metrics, class map and run metadata.
- `training_history.csv`: actual per-epoch/step metrics.
- `classification_report.txt`: object-level diagnostic report after IoU matching.
- `confusion_matrix.png`: diagnostic matrix including background for unmatched objects.
- `training_curves.png`: numeric training/validation history.
- `predictions.csv`: matched objects, false positives and false negatives.
- `training.log`: actual training and exporter messages.
- `sync_manifest.json`: files uploaded/skipped by synchronization.

The object-level report and confusion matrix are diagnostics, not detector AP/mAP. The real detector evaluator must supply AP/mAP. The exporter does not fabricate measurements.

## 3. Exporter integration contract

Training/evaluation code must provide:
- `class_names`: mapping of model class ID to approved display name.
- `evaluation_metrics`: measured metrics from the detector evaluator, including AP/mAP where supported.
- `training_history`: non-empty list of actual per-epoch/step metric dictionaries.
- `evaluation_samples`: per-image ground-truth and prediction objects with `class_id` and `bbox` in `[x_min, y_min, x_max, y_max]` format. Predictions may include `score`.

Example:

```python
from pathlib import Path
import sys

PROJECT_DIR = Path("/content/Test")  # Colab clone location; adjust only if your notebook uses another path.
OUTPUT_DIR = Path("/content/experiment_outputs")
sys.path.insert(0, str(PROJECT_DIR / "kaggle"))

from experiment_logger import configure_training_logger, match_dataset_detections, save_experiment_artifacts

logger = configure_training_logger(OUTPUT_DIR)
# Call logger.info(...) from the actual training loop.

prediction_rows = match_dataset_detections(
    evaluation_samples, class_names=class_names, iou_threshold=0.5
)
save_experiment_artifacts(
    OUTPUT_DIR,
    metrics=evaluation_metrics,
    training_history=training_history,
    prediction_rows=prediction_rows,
    class_names=class_names,
    run_metadata={"dataset": "MIO-TCD Localization", "code_commit": "<actual commit SHA>"},
)
```

## 4. Security and reproducibility

- Keep Kaggle and GitHub credentials in Colab Secrets.
- Never embed tokens in notebook source, command output, logs or artifacts.
- Do not upload datasets, raw images, labels, model weights, checkpoints, archives or caches.
- Record the dataset source/license, approved class mapping, split-manifest checksum, random seed, code commit, model/checkpoint provenance and runtime details.
- Serialize run synchronization; sequential run allocation can race if multiple uploads happen simultaneously.
- Test Colab upload integration and GitHub destination before using it for a real run.

## 5. Current boundary

The first Colab notebook validates dataset structure and annotations only. It does not train a model and does not use this exporter. The training pipeline and Colab-compatible artifact synchronization will be implemented in later approved batches after dataset validation and model selection.
