#!/usr/bin/env python3
"""Upload selected Kaggle experiment outputs to GitHub using the Contents API.

Only files placed in the configured output directory are considered. Dataset files,
model weights, checkpoints, archives, and files over the configured size limit are
excluded by default.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import mimetypes
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote

import requests

ALLOWED_SUFFIXES = {
    ".json", ".csv", ".txt", ".log", ".md",
    ".png", ".jpg", ".jpeg", ".svg", ".pdf",
}
DEFAULT_MAX_BYTES = 20 * 1024 * 1024


def github_request(session: requests.Session, method: str, url: str, **kwargs):
    response = session.request(method, url, timeout=60, **kwargs)
    if not response.ok:
        raise RuntimeError(
            f"GitHub API {method} {url} failed ({response.status_code}): "
            f"{response.text[:1000]}"
        )
    return response.json() if response.content else {}


def upload_file(
    session: requests.Session,
    owner: str,
    repo: str,
    branch: str,
    local_path: Path,
    remote_path: str,
    message: str,
) -> str:
    api_url = (
        f"https://api.github.com/repos/{owner}/{repo}/contents/"
        + quote(remote_path, safe="/")
    )
    encoded = base64.b64encode(local_path.read_bytes()).decode("ascii")
    payload = {
        "message": message,
        "content": encoded,
        "branch": branch,
    }
    result = github_request(session, "PUT", api_url, json=payload)
    return result["content"]["path"]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source-dir", default="/kaggle/working/Test/kaggle_outputs")
    parser.add_argument("--owner", default="adhishmodi")
    parser.add_argument("--repo", default="Test")
    parser.add_argument("--branch", default="main")
    parser.add_argument("--run-id", default=None)
    parser.add_argument("--max-mb", type=int, default=20)
    args = parser.parse_args()

    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise SystemExit(
            "GITHUB_TOKEN is missing. Read it from Kaggle Secrets and set "
            "os.environ['GITHUB_TOKEN'] in the notebook before running this script."
        )

    source_dir = Path(args.source_dir)
    if not source_dir.is_dir():
        raise SystemExit(f"Output directory does not exist: {source_dir}")

    run_id = args.run_id or datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S_UTC")
    max_bytes = args.max_mb * 1024 * 1024
    files = sorted(
        p for p in source_dir.rglob("*")
        if p.is_file() and p.name != "sync_manifest.json"
    )

    session = requests.Session()
    session.headers.update({
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": "2022-11-28",
    })

    uploaded, skipped = [], []
    for path in files:
        relative = path.relative_to(source_dir)
        if path.suffix.lower() not in ALLOWED_SUFFIXES:
            skipped.append({"file": str(relative), "reason": "file type not on allowlist"})
            continue
        if path.stat().st_size > max_bytes:
            skipped.append({"file": str(relative), "reason": f"larger than {args.max_mb} MB"})
            continue
        if path.stat().st_size == 0:
            skipped.append({"file": str(relative), "reason": "empty file"})
            continue

        remote_path = f"experiments/kaggle_runs/{run_id}/{relative.as_posix()}"
        upload_file(
            session, args.owner, args.repo, args.branch, path, remote_path,
            f"Add Kaggle run {run_id}: {relative.as_posix()}",
        )
        uploaded.append(remote_path)
        print(f"Uploaded: {remote_path}")

    manifest = {
        "run_id": run_id,
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_directory": str(source_dir),
        "uploaded_files": uploaded,
        "skipped_files": skipped,
        "note": "No datasets, model weights, checkpoints, or archives are uploaded by this script.",
    }
    manifest_path = source_dir / "sync_manifest.json"
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    remote_manifest = f"experiments/kaggle_runs/{run_id}/sync_manifest.json"
    upload_file(
        session, args.owner, args.repo, args.branch, manifest_path, remote_manifest,
        f"Add Kaggle run {run_id}: sync manifest",
    )

    print(f"\nSync complete. Uploaded {len(uploaded)} files plus the manifest.")
    if skipped:
        print(f"Skipped {len(skipped)} files; see sync_manifest.json.")


if __name__ == "__main__":
    main()
