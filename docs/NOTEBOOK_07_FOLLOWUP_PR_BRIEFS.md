# Notebook 07 — Follow-up PR Briefs

This document turns the remaining work from the Notebook 07 plan into reviewable, separately gated PR briefs. It is a planning artifact, not authorization to implement or execute any task.

**Existing PR allocation:** PR #27 is the Notebook 07 baseline training plan. The Notebook 06 reconciliation is PR #28. Therefore the four follow-up work packages below will receive actual GitHub PR numbers when created; with PR #28 used for this reconciliation, the expected sequence is #29–#32, subject to checking repository history at creation time.

## PR A — Split policy and manifests (expected #29)

**Goal:** reconcile the canonical split configuration with the owner-selected 80/10/10 multi-label policy and produce deterministic, auditable manifests.

**Scope**
- Inspect all available source metadata one final time for camera/sequence/time grouping.
- If grouping is available, design group-aware split; otherwise use image-level multi-label stratification.
- Preserve all images with zero converted target boxes.
- Use 88,000 / 11,000 / 11,000, seed 42, with four-class image-presence stratification.
- Keep the 27,743-image official test pool entirely outside the internal split.
- Update `configs/data/mio_tcd_split_policy.json` and add deterministic manifest-generation/validation code and tests.
- Keep generated manifests free of absolute/local paths and do not commit images, labels, archives or dataset data.

**Acceptance**
- Exact 110,000 image IDs assigned once and only once.
- Exact split counts and no cross-split overlap.
- All-zero/negative images preserved and reported.
- Per-class image prevalence and object-count summaries emitted.
- Repeated runs with the same inputs/config produce identical manifests.
- Group separation proven if grouping fields are discovered.
- Official test pool excluded.
- Tests cover missing IDs, duplicate IDs, unknown classes, empty-target images, count drift and deterministic output.

**Blocked until:** owner explicitly approves split implementation and manifest generation. Do not start training as part of this PR.

## PR B — Dataset adapter and ignored-annotation policy (expected #30)

**Goal:** create a tested MIO-TCD-to-YOLOX data adapter for the four target classes.

**Scope**
- Read canonical class mapping and approved split manifests; do not duplicate class IDs.
- Convert source annotations to the exact target format expected by the pinned YOLOX revision.
- Preserve image IDs and dataset-relative paths.
- Define behavior for images with no converted target objects.
- Resolve ignored source-class boxes explicitly. Either implement and test a correct ignore-region mechanism against the actual YOLOX loss, or obtain owner approval to treat those regions as background and document the limitation.
- Add unit tests and a tiny synthetic fixture; no full dataset training.

**Acceptance**
- Correct four-class IDs/order throughout loader, target tensor and evaluator.
- Known annotation examples convert correctly.
- Empty-target images remain valid samples.
- Ignored annotations do not silently become background without an explicit policy.
- Finite, shape-valid targets and deterministic loader smoke tests.
- No absolute paths, credentials, raw media or full derived labels committed.

**Prerequisite status (2026-12-10):** Notebook 04 split outputs were generated and reviewed; artifact hashes, 110,000 unique IDs and 88,000/11,000/11,000 counts passed. The ignored-source-class policy is implemented in PR #30 as negative objectness-loss masking. GitHub Actions passed on 2026-12-10; independent Z.ai audit and owner review remain pending.

## PR C — Notebook 07 training and evaluation workflow (expected #31)

**Goal:** implement a reproducible, resumable Colab notebook for baseline training and evaluation.

**Scope**
- Runtime/config/source provenance and experiment IDs.
- Data adapter integration and four-class YOLOX-S model head.
- Explicit initialization path: use pretrained weights only if the exact checkpoint license is authoritatively cleared; otherwise use the approved scratch/alternative path.
- Real-batch preflight, T4 memory/throughput pilot, training, validation, checkpoint save/resume, final internal-test evaluation after model/config freeze.
- Detection metrics: precision, recall, mAP@0.50, mAP@0.50:0.95, per-class AP, diagnostic confusion/error summaries.
- Record resource/runtime measurements and limitations.

**Acceptance**
- Small real-batch forward/loss/gradient preflight passes before long training.
- T4 pilot determines realistic batch/epoch budget; no unsupported runtime promises.
- Resume restores model, EMA (if used), optimizer, scheduler, AMP scaler, epoch/step and RNG state.
- Validation is used for model selection; internal test is used once after freeze.
- No metrics are fabricated and no downstream tracking/counting/congestion/real-time claims are inferred from detector metrics.
- Checkpoint license gate is respected.

**Blocked until:** split/manifests and adapter PRs are merged; initialization strategy and training execution are explicitly approved. Notebook implementation approval does not automatically authorize checkpoint download or training.

## PR D — Safe experiment artifact export and GitHub sync (expected #32)

**Goal:** export only curated, reviewable experiment artifacts through a feature branch and pull request.

**Scope**
- Replace unsafe/default sync behavior in `kaggle/sync_results.py` or add a separately tested Colab-compatible exporter.
- Use a strict explicit allowlist (for example: JSON/CSV/Markdown logs and selected PNG plots).
- Deny raw images, dataset files, annotations, archives, weights/checkpoints, secrets, environment files, caches and temporary directories.
- Require feature branch + PR; never push generated outputs directly to `main`.
- Produce a sync manifest with file names, sizes and SHA-256 hashes.

**Acceptance**
- Unit tests prove allowlisted artifacts are included and forbidden artifacts are rejected.
- Branch/PR target is explicit and cannot silently default to `main`.
- No token or credential appears in logs, files or error output.
- Repeated sync is safe and reports changed/unchanged files.
- Failure leaves source artifacts intact and does not partially publish a misleading success state.

**Blocked until:** artifact schema is agreed and owner approves GitHub sync implementation.

## Shared workflow and agent responsibilities

- **ChatGPT:** coordinate architecture, inspect repository state, implement only the approved scope, add tests and prepare PRs.
- **Google AI Studio:** frontend/UI specialist for explicitly assigned work under frontend/**. It is not responsible for ML technical review, YOLOX correctness, dataset adapters or training/evaluation review.
- **Z.ai:** independent technical auditor; review correctness, leakage, ignored-box behavior, metrics, recovery and artifact/security boundaries.
- **Owner:** approves each work package, reviews all PRs and performs merges. No agent merges.

Each PR must state what it does not do, list tests/evidence, link prerequisite PRs, and stop at its own acceptance boundary. Do not combine all four packages into one large implementation PR.
