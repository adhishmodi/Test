# Notebook 07 — Baseline Training and Evaluation Plan

**Repository:** `adhishmodi/Test`  
**Status:** Planning document only — implementation and execution are not approved by this document.  
**Owner:** Adhish (final decision-maker and PR merger)  
**Coordination:** ChatGPT (technical lead), Google AI Studio (Gemini; frontend/UI specialist), Z.ai (independent auditor)

## 1. Purpose and boundaries

Notebook 07 will train and evaluate the first four-class vehicle detector using the MIO-TCD Localization dataset and YOLOX-S (subject to the checkpoint decision below).

This plan does **not** authorize:
- generating or committing split manifests;
- downloading or using any pretrained checkpoint;
- implementing the notebook or changing training code;
- starting training or consuming GPU time;
- merging PRs.

Each item requires a separate owner approval. Agents must work on feature branches and open PRs; no agent commits directly to `main` or merges.

## 2. Current baseline and repository findings

The owner reports that Notebook 06 has been freshly executed in Colab (2026-12-08):
- Python 3.13.16; PyTorch 2.14.1+cu130; torchvision 0.29.1+cu130.
- Tesla T4 with approximately 14.9 GB VRAM.
- YOLOX-S initialized with 8,968,255 parameters.
- Synthetic forward output shape: `(1, 8400, 85)`.
- No training or parameter updates occurred.

The owner also reports a dataset membership audit:
- 110,000 unique labelled image IDs and 110,000 training image files.
- Exact filename-set equality; zero missing, unexpected, duplicate stems, or case-fold collisions.
- No image bytes read and no split manifests generated.
- Audit ZIP: `notebook06_review_20261208T160454Z.zip`; its contents were not independently inspected during preparation of this plan.

**Interpretation:** membership audit PASS only establishes file/label membership consistency. It does not establish split leakage safety, annotation correctness, or training readiness.

### Documentation drift to reconcile

Repository documents inspected during planning still contain older Notebook 06 status:
- `README.md`, `TRAINING_PLAN.md`, `notebooks/README.md`, and `docs/NOTEBOOK_06_DETECTOR_SMOKE_TEST_PLAN.md` describe PR #24 as pending and/or Notebook 06 as not yet executed.
- `DATASET_READINESS.md` and `docs/P5_3_ANNOTATION_PREPROCESSING_PLAN.md` predate the latest owner-reported membership audit.
- `DETAILED_PHASES.md` was not found on `main` during inspection.
- `configs/data/mio_tcd_split_policy.json` still specifies the previous hash-based split and seed `mio-tcd-p5-3-v1`; it does not represent the new policy in this plan.
- `kaggle/sync_results.py` currently defaults to `main` and has a broad extension allowlist. The Notebook 07 workflow must not reuse that behavior unchanged.

These are follow-up documentation/configuration tasks, not permission to modify them as part of Notebook 07 planning.

## 3. Dataset and class contract

Dataset: **MIO-TCD Localization**.

Known dataset facts from the project review:
- 110,000 labelled training image IDs.
- 351,549 source annotation rows.
- Separate official test pool: 27,743 images; no public ground truth was found in the inspected package.
- 313,961 annotations converted to the four target classes.
- 5 mapped target annotations rejected.
- 37,583 source annotations ignored by the four-class mapping.
- 107,859 images contain at least one converted target object; 2,141 images have no converted target objects.

Canonical class IDs from `configs/data/mio_tcd_class_mapping.json`:

| ID | Class |
|---:|---|
| 0 | car |
| 1 | motorcycle |
| 2 | bus |
| 3 | truck |

Keep this mapping identical across annotation conversion, model head, evaluator, plots, and reports.

### Important unresolved annotation issue

Ignored source classes must not silently become ordinary background. If their boxes are simply dropped, the detector may be trained to treat those objects as background, potentially penalizing valid object-like regions.

Before implementation, decide and document one of:
1. implement a verified ignore-region mechanism that masks ignored boxes from relevant loss terms; or
2. explicitly accept the limitation, quantify it, and document the likely effect.

Do not assume that an ignore-region mask is supported by the existing YOLOX loss without inspecting and testing the actual implementation.

## 4. Proposed split policy

Use the owner's requested image-level split:

| Split | Images | Share |
|---|---:|---:|
| Train | 88,000 | 80% |
| Validation | 11,000 | 10% |
| Internal test | 11,000 | 10% |
| **Total** | **110,000** | **100%** |

Requirements:
- Deterministic multi-label stratification by presence/absence of each of the four target classes.
- Preserve all 2,141 images with no converted target objects; do not discard them.
- Random seed: **42**.
- Prefer group-aware separation if camera, sequence, location, or time grouping is discovered. The prior metadata review found no usable grouping candidates, but verify this against the final metadata before splitting.
- Keep the 27,743-image official test pool untouched and out of training, validation, and internal-test metrics.
- Generate manifests only in a separately approved task.
- Validate exact counts, no overlap, complete coverage, deterministic reproducibility, per-class image prevalence, object counts, and negative-image counts before training.

The current repository split config is hash-based with a different seed. It must be deliberately updated through an approved PR before it can be treated as canonical.

## 5. Model and initialization decision

Candidate: **YOLOX-S**, configured for four classes.

| Path | Decision |
|---|---|
| Official YOLOX-S pretrained checkpoint | Preferred only after authoritative license clearance for the exact checkpoint file |
| YOLOX-S from random initialization | Safe fallback if checkpoint rights cannot be verified; expect slower convergence and potentially weaker early results |
| Another detector/checkpoint | Consider only after separately verifying architecture suitability, checkpoint provenance, and license |

The YOLOX source code being Apache-2.0 does **not** establish the license of a separately distributed `yolox_s.pth` checkpoint. Its license remains **BLOCKED**: it has not been downloaded, loaded, or used. Do not download or use it until the exact checkpoint's terms are authoritatively verified.

For the four-class head:
- Set the detector class count to 4.
- Inspect checkpoint key/shape compatibility before loading.
- Explicitly report missing and unexpected keys.
- Do not silently ignore incompatible backbone/neck/head weights.
- Record the initialization source and license evidence in the experiment metadata.

## 6. Initial training configuration to test

These are **pilot candidates**, not final approved hyperparameters:

| Setting | Initial proposal |
|---|---|
| Model | YOLOX-S, 4 classes |
| Input | 640 × 640 |
| Batch size | Benchmark 1, 2, then 4; select only after memory testing |
| Precision | FP16 mixed precision, with scaler/overflow monitoring |
| Optimizer | SGD, momentum 0.9 |
| Weight decay | 0.0005 |
| Schedule | Warmup + cosine decay; begin with 5 warmup epochs |
| EMA | Enable if supported and validate checkpoint save/restore |
| Multi-scale | Off for initial baseline |
| Data workers | Start at 2; tune based on Colab stability |
| Dataset caching | Off initially to avoid RAM pressure |
| Seed | 42, with all relevant RNGs recorded |

YOLOX upstream recipes commonly use much longer schedules (for example, 300 epochs) and multi-GPU batch sizes. Do not copy those settings blindly to a single Colab T4. The effective batch, learning-rate scaling, schedule, and epoch budget must be selected from the measured single-GPU pilot.

## 7. T4 feasibility and execution strategy

A full epoch at 88,000 training images is approximately:
- 22,000 optimizer steps at batch size 4;
- 44,000 steps at batch size 2.

For perspective, 50 epochs at batch 4 would be about 1.1 million steps; 300 epochs would be about 6.6 million steps. These counts are not runtime measurements. Colab resource availability and session duration vary, so a long uninterrupted run must not be assumed.

Recommended sequence:
1. **Preflight:** validate a small real labelled batch, target conversion, model output, loss finiteness, gradients, and one optimizer update.
2. **Throughput pilot:** run a short, bounded pilot and measure step time, peak GPU memory, data-loader wait, and validation cost.
3. **Budget decision:** estimate achievable epochs from measured throughput and the actual available runtime; choose a realistic baseline budget.
4. **Training:** run in recoverable chunks, saving checkpoints and logs.
5. **Validation:** evaluate at planned checkpoints and select the model using validation only.
6. **Final internal test:** run once after model/configuration selection is frozen.

A short pilot is for pipeline and throughput validation, not a statistically meaningful baseline result. Do not claim real-time FPS from training throughput.

## 8. Notebook 07 workflow

Organize the notebook into clear, rerunnable sections:

1. Run configuration and unique experiment ID.
2. Runtime/hardware and dependency verification.
3. Source/config/version verification.
4. Dataset acquisition from the approved Kaggle source.
5. Manifest loading and split-integrity checks.
6. Annotation conversion and four-class mapping validation.
7. Negative-image and ignored-annotation handling.
8. Data loader and augmentation smoke test.
9. YOLOX-S four-class model construction.
10. Explicit initialization/checkpoint decision.
11. Real-batch forward/loss/gradient preflight.
12. Bounded throughput and memory pilot.
13. Training loop with periodic validation.
14. Checkpoint save/resume verification.
15. Validation-based model selection.
16. Final internal-test evaluation after freeze.
17. Per-class and error analysis.
18. Runtime/resource summary.
19. Export selected reports, metrics, plots, and logs.
20. GitHub feature-branch artifact synchronization and final run summary.

Avoid monolithic cells. Each stage should expose clear inputs, outputs, and assertions so another agent can review failures without rerunning the whole notebook.

## 9. Recovery and reproducibility

A resumable checkpoint should include, where supported:
- model weights and EMA weights;
- optimizer and scheduler state;
- AMP GradScaler state;
- epoch and global step;
- Python, NumPy, PyTorch CPU and CUDA RNG states;
- resolved configuration, class mapping, split-manifest hash, and experiment ID.

Save checkpoints periodically and at epoch boundaries. Verify resume by restoring a checkpoint and confirming that training continues with the expected epoch/step and optimizer state. Prefer private session/Drive storage for checkpoints; do not commit model weights to GitHub.

Record package versions, GPU, seed, dataset/source identifiers, manifest hash, hyperparameters, initialization source, start/end times, and any runtime interruption.

## 10. Evaluation and error analysis

Use a proper object-detection evaluator with IoU matching and confidence handling. Report:
- precision and recall;
- mAP@0.50;
- mAP@0.50:0.95;
- per-class AP for car, motorcycle, bus, and truck;
- per-class and aggregate confusion/error summaries;
- false positives and false negatives with selected visual examples;
- validation loss and training/validation curves;
- inference/evaluation runtime and peak memory, with measurement conditions.

The existing `kaggle/experiment_logger.py` includes a greedy IoU confusion-matrix helper; treat it as a diagnostic unless it is independently validated against the selected evaluation protocol. It is not a substitute for a standard mAP evaluator.

Use validation for model selection. Do not tune against the internal test set. Do not evaluate against the official test pool without its labels and an explicitly approved evaluation method.

**Do not claim** tracking accuracy, vehicle counting accuracy, congestion/density accuracy, or real-time capability from detector-only metrics. Those require separate tracking/counting/congestion evaluations.

## 11. Artifacts and GitHub synchronization

Suggested output layout:

```text
outputs/notebook07/<run_id>/
  config_resolved.json
  environment.json
  dataset_summary.json
  split_summary.json
  training_log.csv
  metrics.json
  per_class_metrics.csv
  confusion_matrix.csv
  error_analysis.json
  resource_summary.json
  plots/
    train_loss.png
    validation_metrics.png
    per_class_ap.png
    confusion_matrix.png
  report.md
```

Only commit small, reviewable experiment outputs. Never sync:
- source dataset images, labels, archives, or derived image collections;
- model/checkpoint weights;
- credentials, tokens, environment files, or private paths;
- caches, temporary files, or full runtime directories.

The existing `kaggle/sync_results.py` must not be reused unchanged: it currently defaults to `main` and allows broad file extensions, including image formats. Redesign synchronization to use an explicit artifact allowlist, a dedicated feature branch, and a PR. Never push generated artifacts directly to `main`.

## 12. Acceptance criteria

Notebook 07 is ready for review when:
- [ ] canonical split policy and manifests are approved and validated;
- [ ] ignored-source-class behavior is explicitly decided and tested;
- [ ] four-class mapping is consistent end-to-end;
- [ ] checkpoint license is cleared or scratch initialization is selected;
- [ ] real-batch forward, loss, gradient, and optimizer preflight pass;
- [ ] T4 memory and throughput pilot is recorded;
- [ ] checkpoint save/resume is verified;
- [ ] training and validation logs are reproducible;
- [ ] proper detection metrics and per-class results are generated;
- [ ] internal test is used only after model/config freeze;
- [ ] artifact sync uses an allowlist, feature branch, and PR;
- [ ] no dataset files, weights, secrets, or caches enter GitHub;
- [ ] report states limitations and avoids unsupported downstream claims.

## 13. Three-agent review protocol

### ChatGPT — coordinator and implementation planner
- Maintain the canonical plan and reconcile agent findings.
- Inspect the actual repository code/config before proposing implementation.
- Prepare scoped PRs only after owner approval.
- Do not merge or start training.

### Google AI Studio (Gemini) — frontend/UI specialist
Own only explicitly assigned frontend/UI tasks, primarily under frontend/**. Implement UI work against approved API/data contracts and return the changed paths, screenshots or checks, and integration notes. Google AI Studio is not the project's ML technical reviewer and is not assigned to review YOLOX, dataset adapters, loss functions, training or evaluation. No frontend task is part of PR #30.

### Z.ai — independent auditor
Independently audit split integrity, negative images, ignored boxes, checkpoint licensing/provenance, metric correctness, evaluation leakage, recovery, and artifact security. Return severity-ranked findings and exact evidence. Do not edit files, merge, download weights, generate manifests, or train unless separately assigned and approved.

### Review sequence
1. Send this plan to Z.ai for independent technical audit. Assign Google AI Studio only when a frontend/UI task is ready.
2. Compare findings and resolve disagreements with repository evidence.
3. Present a concise decision log to the owner.
4. Obtain explicit approval for each implementation/execution stage.

## 14. Proposed PR sequence (not created)

| PR | Scope | Approval gate |
|---|---|---|
| #26 | Reconcile stale Notebook 06 documentation and record verified status | Owner approval |
| #27 | Update canonical split policy and generate/validate manifests | Separate explicit approval |
| #28 | Implement/test data adapter and ignored-annotation policy | Separate explicit approval |
| #29 | Implement Notebook 07 training/evaluation workflow | Separate explicit approval |
| #30 | Harden artifact export/sync to feature branch + PR | Separate explicit approval |

Numbers are provisional; check current PR history before assigning actual numbers. No PR in this sequence is implied to be authorized by this plan.

## 15. Open decisions before implementation

1. Ignored source annotations: implement a verified ignore-region loss mask, or accept/document them as background?
2. Checkpoint: can the exact official YOLOX-S checkpoint license be authoritatively cleared, or should the baseline start from scratch?
3. Runtime budget: what measured T4 pilot duration and epoch budget are acceptable?
4. Split metadata: confirm no usable camera/sequence/time grouping fields exist before generating manifests.

---

**Current decision:** approve technical review of this plan only. Dataset split generation, code changes, checkpoint acquisition, and training remain unapproved until the owner explicitly authorizes them.
