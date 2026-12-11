"""Full-corpus MIO-TCD annotation and image-integrity audit."""
from __future__ import annotations

import csv
import math
from collections import Counter, defaultdict
from pathlib import Path
from typing import Iterable

from .inventory import IMAGE_SUFFIXES

COLUMNS = ("image_id", "class", "xmin", "ymin", "xmax", "ymax")
COORDINATE_MODE = "pixel_xyxy_exclusive"


def load_annotations(csv_path: str | Path) -> list[dict]:
    path = Path(csv_path)
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.reader(handle))
    if not rows:
        raise ValueError("Annotation CSV is empty.")
    first = tuple(value.strip().lower() for value in rows[0])
    has_header = first == COLUMNS
    data = rows[1:] if has_header else rows
    records = []
    for line_number, row in enumerate(data, start=2 if has_header else 1):
        if len(row) != len(COLUMNS):
            records.append({"source_row": line_number, "raw": row, "parse_error": "wrong_column_count"})
            continue
        record = dict(zip(COLUMNS, [value.strip() for value in row]))
        record["source_row"] = line_number
        try:
            for key in COLUMNS[2:]:
                record[key] = float(record[key])
        except (TypeError, ValueError):
            record["parse_error"] = "non_numeric_coordinate"
        records.append(record)
    return records


def _image_index(root: Path) -> tuple[dict[str, list[Path]], dict[str, list[Path]]]:
    """Index all supported images without overwriting duplicate names or stems."""
    by_name: dict[str, list[Path]] = defaultdict(list)
    by_stem: dict[str, list[Path]] = defaultdict(list)
    for path in sorted(root.rglob("*")):
        if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES:
            by_name[path.name].append(path)
            by_stem[path.stem].append(path)
    return dict(by_name), dict(by_stem)


def resolve_image(
    image_id: str,
    root: Path,
    by_name: dict[str, list[Path]],
    by_stem: dict[str, list[Path]],
) -> Path | None:
    candidate = Path(str(image_id))
    if candidate.is_absolute() or ".." in candidate.parts:
        return None
    direct = root / candidate
    if direct.is_file() and direct.suffix.lower() in IMAGE_SUFFIXES:
        return direct
    exact_matches = by_name.get(candidate.name, [])
    if len(exact_matches) == 1:
        return exact_matches[0]
    if len(exact_matches) > 1:
        return None
    stem_matches = by_stem.get(candidate.stem, [])
    return stem_matches[0] if len(stem_matches) == 1 else None


def annotation_validation_reasons(coords, width, height, *, parse_error=None, duplicate=False):
    """Canonical row validity rules shared by Notebook 04 audit and YOLOX adapter."""
    reasons = [parse_error] if parse_error else []
    if not parse_error and coords is not None and len(coords) == 4:
        if all(isinstance(value, (int, float)) for value in coords):
            if not all(math.isfinite(value) for value in coords):
                reasons.append("non_finite_coordinate")
            else:
                xmin, ymin, xmax, ymax = coords
                if xmax <= xmin or ymax <= ymin:
                    reasons.append("zero_or_negative_area")
                if width is not None and height is not None:
                    if xmin < 0 or ymin < 0 or xmax > width or ymax > height:
                        reasons.append("out_of_bounds")
    if duplicate:
        reasons.append("duplicate_annotation")
    return sorted(set(reasons))


def audit_annotations(records: Iterable[dict], image_root: str | Path) -> tuple[list[dict], dict]:
    """Audit every annotation and every referenced image.

    Ambiguous image names/stems are reported as unresolved instead of silently
    choosing whichever file happened to be indexed last.
    """
    try:
        from PIL import Image
    except ImportError as exc:  # pragma: no cover - environment-specific
        raise RuntimeError("Pillow is required for image dimension/decode auditing.") from exc

    root = Path(image_root).expanduser().resolve()
    if not root.is_dir():
        raise NotADirectoryError(root)
    by_name, by_stem = _image_index(root)
    records = list(records)
    image_ids = sorted({str(row.get("image_id", "")).strip() for row in records if row.get("image_id")})
    resolved = {image_id: resolve_image(image_id, root, by_name, by_stem) for image_id in image_ids}
    dimensions: dict[str, tuple[int, int] | None] = {}
    decode_errors = {}
    for image_id, path in resolved.items():
        if path is None:
            continue
        try:
            with Image.open(path) as image:
                image.verify()
            with Image.open(path) as image:
                dimensions[image_id] = image.size
        except Exception as exc:
            dimensions[image_id] = None
            decode_errors[image_id] = type(exc).__name__

    audited = []
    reason_counts = Counter()
    seen = set()
    for row in records:
        item = dict(row)
        reasons = []
        if item.get("parse_error"):
            reasons.append(item["parse_error"])
        image_id = str(item.get("image_id", "")).strip()
        path = resolved.get(image_id)
        if not image_id or path is None:
            reasons.append("missing_or_ambiguous_image")
        elif image_id in decode_errors:
            reasons.append("image_decode_error")
        coords = [item.get(key) for key in COLUMNS[2:]]
        size = dimensions.get(image_id)
        width, height = size if size else (None, None)
        duplicate_key = tuple(str(item.get(key, "")) for key in COLUMNS)
        reasons.extend(annotation_validation_reasons(
            coords, width, height, parse_error=item.get("parse_error"),
            duplicate=duplicate_key in seen,
        ))
        seen.add(duplicate_key)
        size = dimensions.get(image_id)
        item.update({
            "resolved_image": path.relative_to(root).as_posix() if path else "",
            "image_width": size[0] if size else "",
            "image_height": size[1] if size else "",
            "status": "invalid" if reasons else "valid",
            "reason_codes": ";".join(sorted(set(reasons))),
        })
        for reason in set(reasons):
            reason_counts[reason] += 1
        audited.append(item)

    summary = {
        "coordinate_mode": COORDINATE_MODE,
        "annotation_rows": len(records),
        "unique_annotated_image_ids": len(image_ids),
        "image_files_discovered": sum(len(paths) for paths in by_name.values()),
        "resolved_image_ids": sum(path is not None for path in resolved.values()),
        "unresolved_image_ids": sum(path is None for path in resolved.values()),
        "image_decode_errors": len(decode_errors),
        "valid_annotation_rows": sum(row["status"] == "valid" for row in audited),
        "invalid_annotation_rows": sum(row["status"] == "invalid" for row in audited),
        "reason_counts": dict(sorted(reason_counts.items())),
    }
    return audited, summary


def write_audit_outputs(audited: list[dict], summary: dict, output_dir: str | Path) -> None:
    import json
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    fields = list(dict.fromkeys(key for row in audited for key in row))
    with (output / "annotation_audit.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(audited)
    invalid = [row for row in audited if row["status"] != "valid"]
    with (output / "invalid_annotations.csv").open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(invalid)
    (output / "audit_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
