"""MIO-TCD adapter for the pinned YOLOX target contract."""
from __future__ import annotations

import csv
import json
import math
from collections import defaultdict
from itertools import chain
from pathlib import Path, PurePosixPath
from typing import Mapping, Sequence

import cv2
import numpy as np

from .audit import annotation_validation_reasons

SOURCE_COLUMNS = ("image_id", "class", "xmin", "ymin", "xmax", "ymax")
SPLITS = ("train", "validation", "internal_test")
DEFAULT_MEAN = (0.485, 0.456, 0.406)
DEFAULT_STD = (0.229, 0.224, 0.225)


def _load_mapping(value):
    if isinstance(value, Mapping):
        return dict(value)
    return json.loads(Path(value).read_text(encoding="utf-8"))


def _safe_path(value: str) -> PurePosixPath:
    path = PurePosixPath(value)
    if not value or "\\" in value or path.is_absolute() or ".." in path.parts or (path.parts and ":" in path.parts[0]):
        raise ValueError(f"Unsafe dataset-relative image path: {value!r}")
    return path


def _load_manifest(path: str | Path, split: str) -> list[dict]:
    if split not in SPLITS:
        raise ValueError(f"split must be one of {SPLITS}")
    required = {
        "image_id", "image_path", "split", "source_annotation_count",
        "invalid_annotation_count", "target_object_count", "has_target_objects",
        "car_count", "motorcycle_count", "bus_count", "truck_count",
    }
    records, ids, paths = [], set(), set()
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = required - set(reader.fieldnames or ())
        if missing:
            raise ValueError(f"Manifest columns missing: {sorted(missing)}")
        for line, row in enumerate(reader, 2):
            image_id, image_path = row["image_id"].strip(), row["image_path"].strip()
            if not image_id or image_id in ids or image_path in paths:
                raise ValueError(f"Blank or duplicate manifest ID/path at line {line}")
            ids.add(image_id)
            paths.add(image_path)
            if row["split"] not in SPLITS:
                raise ValueError(f"Unknown split at manifest line {line}")
            item = dict(row)
            item["_path"] = _safe_path(image_path)
            for key in (
                "source_annotation_count", "invalid_annotation_count",
                "target_object_count", "car_count", "motorcycle_count",
                "bus_count", "truck_count",
            ):
                try:
                    item[key] = int(row[key])
                except (TypeError, ValueError) as exc:
                    raise ValueError(f"Invalid {key} at manifest line {line}") from exc
                if item[key] < 0:
                    raise ValueError(f"Negative {key} at manifest line {line}")
            flag = row["has_target_objects"].strip().lower()
            if flag not in {"true", "false"}:
                raise ValueError(f"Invalid has_target_objects at line {line}")
            item["has_target_objects"] = flag == "true"
            records.append(item)
    selected = [row for row in records if row["split"] == split]
    if not selected:
        raise ValueError(f"No manifest rows for split {split}")
    return selected


def _load_annotations(path, known_ids: set[str], allowed_classes: set[str]):
    grouped = defaultdict(list)
    seen_rows = set()
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.reader(handle)
        first = next(reader, None)
        if first is None:
            raise ValueError("Source annotation CSV is empty")
        has_header = tuple(v.strip().lower() for v in first) == SOURCE_COLUMNS
        rows = reader if has_header else chain((first,), reader)
        for line, row in enumerate(rows, 2 if has_header else 1):
            if len(row) != 6:
                raise ValueError(f"Expected six columns at annotation row {line}")
            image_id, source_class, *raw = [v.strip() for v in row]
            if not image_id or not source_class:
                raise ValueError(f"Blank image ID/class at annotation row {line}")
            if source_class not in allowed_classes:
                raise ValueError(f"Unknown source class {source_class!r} at row {line}")
            if image_id not in known_ids:
                continue
            try:
                coords, parse_error = tuple(float(v) for v in raw), None
            except ValueError:
                coords, parse_error = None, "non_numeric_coordinate"
            # Match audit.load_annotations exactly: coordinates parsed before
            # duplicate detection are stringified as floats; values after the
            # first parse failure remain their original strings.
            duplicate_coordinates = []
            parse_failed = False
            for value in raw:
                if parse_failed:
                    duplicate_coordinates.append(value)
                    continue
                try:
                    duplicate_coordinates.append(str(float(value)))
                except ValueError:
                    duplicate_coordinates.append(value)
                    parse_failed = True
            duplicate_key = tuple([image_id, source_class, *duplicate_coordinates])
            duplicate = duplicate_key in seen_rows
            seen_rows.add(duplicate_key)
            grouped[image_id].append({
                "class": source_class, "coords": coords,
                "parse_error": parse_error, "duplicate": duplicate,
            })
    missing = known_ids - set(grouped)
    if missing:
        raise ValueError(f"Manifest images missing source annotations: {sorted(missing)[:5]}")
    return dict(grouped)


class MioTCDYOLOXDataset:
    """Four-class dataset returning YOLOX pixel-space targets and ignore boxes.

    Mapped targets are [class_id, cx, cy, width, height] in resized pixels.
    Ignored source classes are separate XYXY boxes in the same image canvas.
    """

    def __init__(
        self,
        dataset_root: str | Path,
        annotation_csv: str | Path,
        split_manifest_csv: str | Path,
        mapping_config: str | Path | Mapping,
        split: str = "train",
        input_size: tuple[int, int] = (640, 640),
        mean: Sequence[float] = DEFAULT_MEAN,
        std: Sequence[float] = DEFAULT_STD,
    ):
        self.dataset_root = Path(dataset_root).expanduser().resolve()
        if not self.dataset_root.is_dir():
            raise NotADirectoryError(self.dataset_root)
        if len(input_size) != 2 or any(int(v) <= 0 for v in input_size):
            raise ValueError("input_size must contain two positive integers")
        self.input_size = tuple(map(int, input_size))
        self.mean = np.asarray(mean, dtype=np.float32).reshape(1, 1, 3)
        self.std = np.asarray(std, dtype=np.float32).reshape(1, 1, 3)
        if np.any(self.std <= 0):
            raise ValueError("Normalization std values must be positive")

        mapping = _load_mapping(mapping_config)
        self.classes = tuple(mapping.get("target_classes", ()))
        self.source_to_target = mapping.get("source_to_target")
        self.class_ids = mapping.get("class_ids")
        expected = {name: i for i, name in enumerate(self.classes)}
        if not self.classes or not isinstance(self.source_to_target, Mapping) or self.class_ids != expected:
            raise ValueError(f"Invalid canonical class mapping; expected IDs {expected}")
        if any(v is not None and v not in expected for v in self.source_to_target.values()):
            raise ValueError("Mapping references an unknown target class")

        self.records = _load_manifest(split_manifest_csv, split)
        self.split = split
        ids = {row["image_id"] for row in self.records}
        self.annotations = _load_annotations(annotation_csv, ids, set(self.source_to_target))
        self.source_annotation_rows = sum(map(len, self.annotations.values()))

    def __len__(self):
        return len(self.records)

    def __getitem__(self, index):
        record = self.records[index]
        image_path = (self.dataset_root / record["_path"]).resolve()
        if self.dataset_root not in image_path.parents:
            raise ValueError("Resolved image path escapes dataset root")
        if not image_path.is_file():
            raise FileNotFoundError(image_path)
        image = cv2.imread(str(image_path), cv2.IMREAD_COLOR)
        if image is None:
            raise ValueError(f"OpenCV could not decode {record['image_path']}")
        height, width = image.shape[:2]
        out_h, out_w = self.input_size
        ratio = min(out_h / height, out_w / width)
        resized_w, resized_h = max(1, int(width * ratio)), max(1, int(height * ratio))
        image = cv2.resize(image, (resized_w, resized_h), interpolation=cv2.INTER_LINEAR)
        canvas = np.full((out_h, out_w, 3), 114, dtype=np.uint8)
        canvas[:resized_h, :resized_w] = image
        image = (canvas[:, :, ::-1].astype(np.float32) / 255.0 - self.mean) / self.std
        image = np.ascontiguousarray(image.transpose(2, 0, 1), dtype=np.float32)

        targets, ignored = [], []
        invalid_rows = ignored_rows = 0
        annotations = self.annotations[record["image_id"]]
        for annotation in annotations:
            coords = annotation["coords"]
            reasons = annotation_validation_reasons(
                coords, width, height, parse_error=annotation.get("parse_error"),
                duplicate=annotation.get("duplicate", False),
            )
            target_class = self.source_to_target[annotation["class"]]
            if reasons:
                invalid_rows += 1
                continue
            x1, y1, x2, y2 = (v * ratio for v in coords)
            if target_class is None:
                ignored.append((x1, y1, x2, y2))
                ignored_rows += 1
            else:
                class_id = self.class_ids[target_class]
                targets.append((class_id, (x1 + x2) / 2, (y1 + y2) / 2, x2 - x1, y2 - y1))

        if len(annotations) != record["source_annotation_count"]:
            raise ValueError(f"Source annotation count mismatch for {record['image_id']}")
        if invalid_rows != record["invalid_annotation_count"]:
            raise ValueError(
                f"Invalid annotation count mismatch for {record['image_id']}: "
                f"manifest={record['invalid_annotation_count']} adapter={invalid_rows}"
            )
        counts = {name: 0 for name in self.classes}
        for target in targets:
            counts[self.classes[int(target[0])]] += 1
        for name in self.classes:
            if counts[name] != record[f"{name}_count"]:
                raise ValueError(f"{name} count mismatch for {record['image_id']}")
        if len(targets) != record["target_object_count"] or bool(targets) != record["has_target_objects"]:
            raise ValueError(f"Target summary mismatch for {record['image_id']}")

        return {
            "image": image,
            "targets": np.asarray(targets, dtype=np.float32).reshape(-1, 5),
            "ignore_boxes": np.asarray(ignored, dtype=np.float32).reshape(-1, 4),
            "image_id": record["image_id"],
            "image_path": record["image_path"],
            "original_size": (height, width),
            "resize_ratio": ratio,
            "source_annotation_count": len(annotations),
            "valid_target_count": len(targets),
            "valid_ignored_annotation_count": ignored_rows,
            "invalid_annotation_count": invalid_rows,
        }

    @staticmethod
    def collate_fn(samples: list[dict]) -> dict:
        if not samples:
            raise ValueError("Cannot collate an empty batch")
        try:
            import torch
        except ImportError as exc:
            raise RuntimeError("PyTorch is required to collate YOLOX batches") from exc
        images = torch.from_numpy(np.stack([s["image"] for s in samples]))
        max_labels = max(1, max(len(s["targets"]) for s in samples))
        targets = torch.zeros((len(samples), max_labels, 5), dtype=torch.float32)
        for i, sample in enumerate(samples):
            values = torch.from_numpy(sample["targets"])
            if len(values):
                targets[i, :len(values)] = values
        return {
            "images": images,
            "targets": targets,
            "ignore_boxes": [torch.from_numpy(s["ignore_boxes"]) for s in samples],
            "metadata": [
                {k: s[k] for k in ("image_id", "image_path", "original_size", "resize_ratio")}
                for s in samples
            ],
        }
