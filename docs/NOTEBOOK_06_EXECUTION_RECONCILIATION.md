# Notebook 06 — Execution Evidence Reconciliation

**Disposition: COMPLETED / CLOSED — PASS (2026-12-08).**  
**Purpose:** one concise current-state record to supersede stale implementation snapshots elsewhere in the Notebook 06 plan.

## Verified execution record

The owner reports the fresh Colab execution and Z.ai's independent review passed.

### Environment and synthetic detector smoke test

- Run ID: `20261207T122238Z`.
- Notebook source commit: `2afac2a56648c8d7eae1f3f674e92218f363ae73`.
- Project commit recorded in the execution report: `d461acf9`.
- Python 3.13.16; PyTorch 2.14.1+cu130; torchvision 0.29.1+cu130.
- GPU: NVIDIA Tesla T4, approximately 14.9 GB VRAM.
- YOLOX-S initialized with 8,968,255 parameters.
- Synthetic input: `(1, 3, 640, 640)`; output: `(1, 8400, 85)`.
- All six structural, numerical and repeatability assertions passed.
- Z.ai review verdict: PASS.

This proves the environment/architecture/synthetic-forward smoke-test scope only. It does not prove detector accuracy, real-data loading, training readiness or downstream traffic-system performance.

### Exact labelled-image membership audit

The subsequent owner-supplied review ZIP, `notebook06_review_20261208T160454Z.zip`, records:

| Check | Result |
|---|---:|
| Unique labelled image IDs | 110,000 |
| Expected training image files | 110,000 |
| Missing IDs | 0 |
| Unexpected file stems | 0 |
| Duplicate stems | 0 |
| Case-insensitive collisions | 0 |
| Exact filename-set equality | PASS |
| Image bytes read by this audit | 0 |
| Split manifests created | 0 |

The ZIP was reported as checksum-verified (18 entries) by the owner. The archive itself was not re-opened as part of this documentation reconciliation, so this record attributes the evidence to the supplied execution/review report.

**Interpretation:** the audit proves filename membership only. It does not decode image contents, verify pixel-level integrity, or establish group/sequence/near-duplicate leakage safety.

## Gates that remain closed

| Item | Current state |
|---|---|
| Official YOLOX-S pretrained checkpoint | **BLOCKED** — separate weight license/redistribution terms remain unclear; not downloaded, loaded or used |
| Real labelled-image batch / loss / backward | **NOT RUN / BLOCKED** — no real image batch loaded |
| Training / optimizer updates | **NOT PERFORMED** — zero optimizer steps and zero parameter updates |
| Internal split manifests | **NOT CREATED** |
| Official 27,743-image test pool | Untouched; no public ground truth was found in the inspected package |

YOLOX source-code Apache-2.0 licensing is not evidence that the separate pretrained weights carry the same license.

## Notebook 07 handoff

The owner-selected *internal* split policy for a future separately approved manifest task is:

- 88,000 train / 11,000 validation / 11,000 internal test (80/10/10).
- Deterministic image-level multi-label stratification based on presence of car, motorcycle, bus and truck.
- Preserve images with no converted target boxes.
- Seed 42.
- Keep the separate 27,743-image official test pool untouched.
- If camera/sequence/temporal grouping metadata is discovered before manifest generation, prefer group-aware splitting.

This is not an official MIO-TCD benchmark split. The current `configs/data/mio_tcd_split_policy.json` still describes the earlier hash-based strategy and must not silently override this selected policy. Reconcile it only in the separately approved split-manifest PR.

## Source-of-truth rule

This reconciliation supersedes any earlier “pending”, “not executed”, “membership unresolved”, or “next action: merge PR #24 / run Notebook 06” status wording. Earlier implementation/audit notes may remain as chronological history only when clearly marked as superseded.

Notebook 06 is closed. Do not reopen it for checkpoint licensing, split generation, real-data training, or Notebook 07 implementation.
