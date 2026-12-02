# Kaggle ↔ GitHub experiment-result sync

This helper sends selected experiment outputs from Kaggle to the repository using
the GitHub Contents API. It does not require a Git clone/push operation after the
repository has been cloned.

## 1. Create a GitHub token

Create a **fine-grained personal access token** for only
`adhishmodi/Test`, with **Repository permissions → Contents: Read and write**.
No Issues, Actions, Administration, or workflow permissions are needed.

Store the token in Kaggle as a secret named `GITHUB_TOKEN`. Never paste the token
into a notebook cell, commit it, print it, or include it in an output file.

## 2. Prepare the Kaggle output folder

Save only files intended for sharing in:

```text
/kaggle/working/Test/kaggle_outputs/
```

Recommended contents:
- `training.log` — training progress and epoch logs
- `metrics.json` — final evaluation metrics
- `metrics.csv` — per-epoch or per-class metrics
- `errors/` — error summaries and misclassified-example reports
- `plots/` — selected PNG/JPG/SVG plots

Do not put datasets, credentials, raw images, model weights, checkpoints, or caches
in this folder. The script also filters by file extension and skips files larger
than 20 MB by default.

## 3. Run from a Kaggle notebook

After cloning the repository, run:

```python
from kaggle_secrets import UserSecretsClient
import os
import subprocess
import sys

PROJECT_DIR = "/kaggle/working/Test"
OUTPUT_DIR = f"{PROJECT_DIR}/kaggle_outputs"

token = UserSecretsClient().get_secret("GITHUB_TOKEN")
os.environ["GITHUB_TOKEN"] = token

subprocess.run(
    [
        sys.executable,
        f"{PROJECT_DIR}/kaggle/sync_results.py",
        "--source-dir", OUTPUT_DIR,
        "--owner", "adhishmodi",
        "--repo", "Test",
        "--branch", "main",
    ],
    check=True,
)
```

Run this cell only after training/evaluation has written the selected outputs.
The token is passed through the process environment and is not written to disk.

## 4. Where results appear

Each sync creates a timestamped folder:

```text
experiments/kaggle_runs/<RUN_ID>/
```

The folder contains uploaded logs, metrics, selected plots, and
`sync_manifest.json`. The manifest records uploaded and skipped files.

## 5. Notes and limitations

- The Kaggle session must have working Internet access and the GitHub API must be
  reachable. A successful clone is a good first connectivity check.
- The token needs Contents read/write access to this repository.
- The default branch is `main`; use another branch only if it exists and you
  intentionally want results there.
- The GitHub Contents API creates one commit per uploaded file. Keep the output
  folder curated rather than uploading every intermediate artifact.
- This is a one-way results upload. It does not change project source code or
  download results into ChatGPT automatically.
