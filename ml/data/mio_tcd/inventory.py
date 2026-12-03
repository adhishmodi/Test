"""Inventory MIO-TCD source files without copying dataset contents."""
from __future__ import annotations

from collections import Counter
from pathlib import Path

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def build_inventory(root: str | Path) -> dict:
    root = Path(root).expanduser().resolve()
    if not root.is_dir():
        raise NotADirectoryError(root)
    files = sorted(path for path in root.rglob("*") if path.is_file())
    extensions = Counter(path.suffix.lower() or "[no extension]" for path in files)
    annotations = [p for p in files if p.suffix.lower() == ".csv"]
    images = [p for p in files if p.suffix.lower() in IMAGE_SUFFIXES]
    readmes = [p for p in files if p.name.lower().startswith("readme")]
    return {
        "root_name": root.name,
        "file_count": len(files),
        "image_count": len(images),
        "annotation_csv_files": [p.relative_to(root).as_posix() for p in annotations],
        "readme_files": [p.relative_to(root).as_posix() for p in readmes],
        "extension_counts": dict(sorted(extensions.items())),
        "image_directories": sorted({p.parent.relative_to(root).as_posix() for p in images}),
    }
