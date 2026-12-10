# Notebook 04 — Split Manifest Implementation (PR #29)

## Purpose and boundary

This change implements the owner-approved internal split policy in reusable Python code and Notebook 04. It does **not** execute Colab, write actual dataset manifests, train a model, download weights, or include dataset-derived files in GitHub.

The next owner action after merging is to execute Notebook 04 in Colab and submit its output ZIP for review. The manifests are not accepted until their run evidence is reviewed.

## Canonical policy

- Source: the 110,000-image labelled training pool represented by `MIO-TCD-Localization/gt_train.csv`.
- Exact partition sizes: 88,000 train, 11,000 validation and 11,000 internal test.
- Ratios: 80/10/10; integer seed 42.
- Stratification signal: per-image presence of the canonical target classes car, motorcycle, bus and truck.
- Keep every labelled-pool image, including images with zero converted target objects.
- The separate 27,743-image official test pool is never included.
- This is an internal project split, not an official MIO-TCD benchmark split.

The source package review and Notebook 06 membership audit found no camera/sequence/temporal grouping metadata and confirmed the 110,000 labelled IDs match the expected training image files. Notebook 04 rechecks grouping metadata on each run. If grouping metadata appears or the labelled-pool count changes, it stops before writing manifests.

## Implementation

- `configs/data/mio_tcd_split_policy.json` is now version 2.0.0 and records the approved policy.
- `ml/data/mio_tcd/splits.py` performs deterministic, rarity-first greedy multi-label allocation with exact partition capacities and stable SHA-256 tie-breaking.
- The utility validates IDs, paths, class fields, counts, policy ratios, expected image count and duplicate paths.
- Per-split summaries report image counts, positive/negative images, class-presence counts and object counts.
- Provenance records SHA-256 hashes for the source annotation CSV, class mapping, split policy and generated manifest.
- Notebook 04 uses the canonical class mapping and split policy; README references to the already-reviewed official pool definitions are retained as evidence, not treated as a new blocker.
- Generated files are CSV/JSON metadata only. Dataset images, full annotations, archives, credentials and model weights remain excluded.

## Required owner-side validation

1. Run Notebook 04 in Colab against the intended dataset snapshot.
2. Confirm 110,000 unique labelled IDs and exact split counts of 88,000 / 11,000 / 11,000.
3. Confirm no duplicate IDs or image paths and no cross-split overlap.
4. Confirm all images with zero converted target objects remain in the manifest.
5. Review class image-presence and object-count summaries.
6. Verify the official 27,743-image test pool is excluded.
7. Verify repeated runs with the same source/config produce identical manifest hashes.
8. Share the output ZIP for ChatGPT and Z.ai review before treating the manifests as accepted.

## Tests added

`tests/test_mio_tcd_splits.py` covers exact split capacities, complete unique membership, negative-image preservation, deterministic output, input-order independence, duplicate/missing IDs, duplicate paths, invalid paths, unknown classes, count drift, policy validation and provenance output.

## Not included

- Dataset image copying or image uploads.
- Official test-pool use.
- YOLOX dataset adapter or ignored-region loss behavior (PR #30).
- Training, optimizer updates, checkpoint download or evaluation (PR #31).
- GitHub experiment artifact synchronization (PR #32).
