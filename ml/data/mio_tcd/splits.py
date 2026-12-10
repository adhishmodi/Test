"""Deterministic, image-level multi-label split manifests for MIO-TCD."""
from __future__ import annotations

import csv
import hashlib
import json
from collections import Counter
from pathlib import Path, PurePosixPath
from typing import Iterable, Mapping, Sequence

SPLIT_NAMES = ("train", "validation", "internal_test")


def _stable_key(seed: int, value: str) -> str:
    return hashlib.sha256(f"{seed}:{value}".encode("utf-8")).hexdigest()


def _allocate_counts(total: int, ratios: Mapping[str, float]) -> dict[str, int]:
    names = tuple(ratios)
    raw = {name: total * float(ratios[name]) for name in names}
    counts = {name: int(raw[name]) for name in names}
    remainder = total - sum(counts.values())
    order = sorted(names, key=lambda name: (-(raw[name] - counts[name]), names.index(name)))
    for name in order[:remainder]:
        counts[name] += 1
    return counts


def _validate_policy(policy: Mapping) -> tuple[dict[str, float], int]:
    ratios = policy.get("ratios")
    if not isinstance(ratios, dict) or tuple(ratios) != SPLIT_NAMES:
        raise ValueError(f"Policy ratios must define splits in this order: {SPLIT_NAMES}.")
    ratios = {name: float(ratios[name]) for name in SPLIT_NAMES}
    if any(value <= 0 for value in ratios.values()) or abs(sum(ratios.values()) - 1.0) > 1e-9:
        raise ValueError("Split ratios must be positive and sum to 1.0.")
    seed = policy.get("seed")
    if not isinstance(seed, int) or isinstance(seed, bool):
        raise ValueError("Split seed must be an integer.")
    return ratios, seed


def build_split_manifest(
    image_records: Iterable[Mapping],
    policy: Mapping,
    target_classes: Sequence[str],
) -> tuple[list[dict], dict]:
    """Assign every unique labelled-pool image exactly once.

    Each input record needs image_id, image_path and per-class object counts
    named '<class>_count'. Empty/negative images are retained.
    """
    ratios, seed = _validate_policy(policy)
    classes = tuple(target_classes)
    if not classes or len(set(classes)) != len(classes):
        raise ValueError("target_classes must be non-empty and unique.")

    records: dict[str, dict] = {}
    for source in image_records:
        image_id = str(source.get("image_id", "")).strip()
        image_path = str(source.get("image_path", "")).strip().replace(chr(92), "/")
        if not image_id or not image_path:
            raise ValueError("Every image record must contain image_id and image_path.")
        if PurePosixPath(image_path).is_absolute() or ".." in PurePosixPath(image_path).parts or (len(image_path) > 1 and image_path[1] == ":"):
            raise ValueError(f"Image path must be dataset-relative: {image_path}")
        if image_id in records:
            raise ValueError(f"Duplicate image_id: {image_id}")
        unknown_count_fields = {key[:-6] for key in source if key.endswith("_count")} - set(classes) - {"source_annotation", "invalid_annotation", "target_object"}
        if unknown_count_fields:
            raise ValueError(f"Unknown target class count fields: {sorted(unknown_count_fields)}")
        item = {"image_id": image_id, "image_path": image_path}
        for class_name in classes:
            count = source.get(f"{class_name}_count", 0)
            if not isinstance(count, int) or isinstance(count, bool) or count < 0:
                raise ValueError(f"Invalid {class_name}_count for {image_id}: {count!r}")
            item[f"{class_name}_count"] = count
        item["source_annotation_count"] = int(source.get("source_annotation_count", 0))
        item["invalid_annotation_count"] = int(source.get("invalid_annotation_count", 0))
        item["target_object_count"] = sum(item[f"{name}_count"] for name in classes)
        item["has_target_objects"] = item["target_object_count"] > 0
        records[image_id] = item

    paths = [record["image_path"] for record in records.values()]
    if len(paths) != len(set(paths)):
        raise ValueError("Duplicate image_path values are not allowed.")

    ordered = list(records.values())
    total = len(ordered)
    expected = policy.get("expected_image_count")
    if expected is not None and total != int(expected):
        raise ValueError(f"Expected {expected} unique images, received {total}.")
    if total == 0:
        raise ValueError("Cannot split an empty image pool.")

    capacities = _allocate_counts(total, ratios)
    class_totals = {
        name: sum(record[f"{name}_count"] > 0 for record in ordered)
        for name in classes
    }
    assigned = {name: 0 for name in SPLIT_NAMES}
    class_assigned = {split: Counter() for split in SPLIT_NAMES}
    class_targets = {
        name: _allocate_counts(class_totals[name], ratios)
        for name in classes
    }

    def rarity(record: dict) -> tuple[float, str]:
        present = [name for name in classes if record[f"{name}_count"] > 0]
        score = sum(1.0 / max(class_totals[name], 1) for name in present)
        return (-score, _stable_key(seed, record["image_id"]))

    # Place rare-class images first; stable hashes make tie-breaking reproducible.
    ordered.sort(key=rarity)
    assignments: dict[str, str] = {}
    for record in ordered:
        present = [name for name in classes if record[f"{name}_count"] > 0]
        available = [split for split in SPLIT_NAMES if assigned[split] < capacities[split]]
        if not available:
            raise AssertionError("Split capacity exhausted before all images were assigned.")

        def split_score(split: str) -> tuple[float, str]:
            capacity_deficit = (capacities[split] - assigned[split]) / capacities[split]
            label_deficit = 0.0
            for class_name in present:
                target = class_targets[class_name][split]
                if target:
                    label_deficit += max(target - class_assigned[split][class_name], 0) / target
            # Prefer a split with the largest remaining label and capacity deficits.
            score = label_deficit + capacity_deficit * 0.25
            return (score, _stable_key(seed, f"{record['image_id']}:{split}"))

        chosen = max(available, key=split_score)
        assignments[record["image_id"]] = chosen
        assigned[chosen] += 1
        for class_name in present:
            class_assigned[chosen][class_name] += 1

    rows = []
    for image_id in sorted(records):
        row = dict(records[image_id])
        row["split"] = assignments[image_id]
        rows.append(row)

    if len(rows) != total or len({row["image_id"] for row in rows}) != total:
        raise AssertionError("Manifest does not contain each image exactly once.")
    actual_counts = Counter(row["split"] for row in rows)
    if dict(actual_counts) != capacities:
        raise AssertionError(f"Split sizes differ from policy: {dict(actual_counts)} != {capacities}")

    distribution = {}
    for split in SPLIT_NAMES:
        subset = [row for row in rows if row["split"] == split]
        distribution[split] = {
            "image_count": len(subset),
            "negative_image_count": sum(not row["has_target_objects"] for row in subset),
            "positive_image_count": sum(row["has_target_objects"] for row in subset),
            "class_image_presence": {
                name: sum(row[f"{name}_count"] > 0 for row in subset)
                for name in classes
            },
            "class_object_counts": {
                name: sum(row[f"{name}_count"] for row in subset)
                for name in classes
            },
        }

    summary = {
        "status": "generated",
        "strategy": policy["strategy"],
        "seed": seed,
        "total_images": total,
        "split_counts": capacities,
        "negative_image_count": sum(not row["has_target_objects"] for row in rows),
        "positive_image_count": sum(row["has_target_objects"] for row in rows),
        "class_image_presence_totals": class_totals,
        "class_image_presence_targets": class_targets,
        "distribution_by_split": distribution,
        "official_test_pool_included": False,
        "leakage_limitation": policy["leakage_limitation"],
    }
    return rows, summary


def write_split_outputs(
    rows: Sequence[Mapping],
    summary: Mapping,
    output_dir: str | Path,
    policy: Mapping,
    mapping: Mapping,
    source_annotation_sha256: str,
) -> dict:
    """Write portable CSV/JSON outputs and checksums; never copy source data."""
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    manifest_path = output / "image_split_manifest.csv"
    fields = list(rows[0]) if rows else []
    with manifest_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)

    summary_path = output / "split_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    manifest_hash = hashlib.sha256(manifest_path.read_bytes()).hexdigest()
    policy_hash = hashlib.sha256(json.dumps(policy, sort_keys=True).encode("utf-8")).hexdigest()
    mapping_hash = hashlib.sha256(json.dumps(mapping, sort_keys=True).encode("utf-8")).hexdigest()
    metadata = {
        "source_annotation_sha256": source_annotation_sha256,
        "policy_sha256": policy_hash,
        "class_mapping_sha256": mapping_hash,
        "manifest_sha256": manifest_hash,
        "manifest_rows": len(rows),
        "files": [manifest_path.name, summary_path.name],
    }
    (output / "split_provenance.json").write_text(
        json.dumps(metadata, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return metadata
