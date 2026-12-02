# Kaggle experiment artifacts and GitHub synchronization

This workflow records each completed ML Project 2 training/evaluation run and
uploads the selected artifacts to GitHub.

## 1. Repository structure

\`\`\`text
experiments/kaggle_runs/
├── run_001/
│   ├── metrics.json
│   ├── training_history.csv
│   ├── classification_report.txt
│   ├── confusion_matrix.png
│   ├── training_curves.png
│   ├── predictions.csv
│   ├── training.log
│   └── sync_manifest.json
└── run_002/
    └── ...
\`\`\`

The uploader finds the highest existing \`run_NNN\` folder on the target branch
and allocates the next number. Run only one synchronization at a time; two
simultaneous uploads could select the same next ID.

## 2. Artifact meaning

| File | Contents |
|---|---|
| \`metrics.json\` | Measured detection metrics, class map, run metadata and UTC timestamp |
| \`training_history.csv\` | Actual epoch/step metrics from the training loop |
| \`classification_report.txt\` | Class precision, recall, F1 and support after IoU object matching |
| \`confusion_matrix.png\` | Object-level confusion matrix, including background for unmatched objects |
| \`training_curves.png\` | Numeric training/validation history columns plotted over epochs/steps |
| \`predictions.csv\` | Matched objects, false positives and false negatives |
| \`training.log\` | Training and exporter log messages |
| \`sync_manifest.json\` | Files uploaded and skipped by the synchronization script |

The class report and confusion matrix are diagnostics after box matching, not
AP/mAP. Pass actual AP/mAP and other detector metrics from the model evaluator
into \`metrics.json\`; the exporter never fabricates measurements.

## 3. Notebook integration contract

The checked-in notebook currently inspects the MIO-TCD Localization dataset and
tests repository synchronization; it does not yet contain a model-training or
evaluation loop. Once that pipeline exists, it must provide:

- \`class_names\`: mapping of model class ID to display name.
- \`evaluation_metrics\`: measured detector metrics from the evaluator.
- \`training_history\`: list of per-epoch/step dictionaries, such as
  \`{"epoch": 1, "train_loss": 2.1, "val_loss": 2.4}\`.
- \`evaluation_samples\`: per-image records containing \`image_id\`,
  \`ground_truth\` and \`predictions\`. Each object has \`class_id\` and
  \`bbox\` in \`[x_min, y_min, x_max, y_max]\` format. Predictions may also
  contain \`score\`.

Call the helper after training/evaluation:

\`\`\`python
from pathlib import Path
import sys

PROJECT_DIR = Path("/kaggle/working/Test")
OUTPUT_DIR = PROJECT_DIR / "kaggle_outputs"
sys.path.insert(0, str(PROJECT_DIR / "kaggle"))

from experiment_logger import (
    configure_training_logger,
    match_dataset_detections,
    save_experiment_artifacts,
)

# Initialize this before the training loop to capture its log messages.
logger = configure_training_logger(OUTPUT_DIR)
# Inside the training loop, use logger.info(...) for epoch summaries.

prediction_rows = match_dataset_detections(
    evaluation_samples, class_names=class_names, iou_threshold=0.5
)
save_experiment_artifacts(
    OUTPUT_DIR,
    metrics=evaluation_metrics,
    training_history=training_history,
    prediction_rows=prediction_rows,
    class_names=class_names,
    run_metadata={
        "dataset": "MIO-TCD Localization",
        # Record actual model/version, seed, image size, split and runtime here.
    },
)
\`\`\`

The matcher uses greedy, class-agnostic IoU matching. Wrong-class matches become
off-diagonal confusion-matrix entries; unmatched ground-truth objects are false
negatives and unmatched predictions are false positives. This is a diagnostic
class-assignment report, not a replacement for the detector's AP/mAP evaluator.

## 4. Upload from Kaggle

After the exporter has generated the artifacts:

\`\`\`python
from kaggle_secrets import UserSecretsClient
import os
import subprocess
import sys

PROJECT_DIR = "/kaggle/working/Test"
OUTPUT_DIR = f"{PROJECT_DIR}/kaggle_outputs"
os.environ["GITHUB_TOKEN"] = UserSecretsClient().get_secret("GITHUB_TOKEN")

subprocess.run(
    [
        sys.executable,
        f"{PROJECT_DIR}/kaggle/sync_results.py",
        "--source-dir", OUTPUT_DIR,
        "--owner", "adhishmodi",
        "--repo", "Test",
        "--branch", "main",
        # Omit --run-id: the script allocates run_001, run_002, etc.
    ],
    check=True,
)
\`\`\`

The token is read from Kaggle Secrets and passed through the process environment.
Never hardcode, print or save it in an artifact.

## 5. Safety and reproducibility

- Do not put datasets, raw images, credentials, model weights, checkpoints,
  archives or caches in \`kaggle_outputs/\`.
- Only selected text/CSV/JSON/image/PDF extensions are accepted; empty files and
  files over 20 MB are skipped by default.
- Existing \`sync_manifest.json\` is excluded from the next source scan.
- GitHub Contents API creates one commit per uploaded file; keep each run curated.
- Upload is one-way and does not automatically pull results into Kaggle or ChatGPT.
- Preserve dataset split, class mapping and evaluation settings across comparable
  runs; record any changes in \`metrics.json\`.

## 6. Current implementation boundary

The exporter is ready to consume actual training/evaluation outputs. The current
notebook has no model-training/evaluation loop yet, so it must not generate
placeholder metrics, predictions or plots. The final notebook integration cell
will skip artifact creation until the required real variables are available.
