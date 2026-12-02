"""Framework-independent experiment artifact export for MIO-TCD detection runs."""
from __future__ import annotations
import csv, json, logging, math
from datetime import datetime, timezone
from pathlib import Path

BACKGROUND = "__background__"
FIELDS = ["image_id", "gt_class", "pred_class", "confidence", "iou", "status", "gt_bbox", "pred_bbox"]

def _json_default(value):
    if hasattr(value, "item"):
        return value.item()
    if isinstance(value, Path):
        return str(value)
    raise TypeError(f"Not JSON serializable: {type(value).__name__}")

def configure_training_logger(output_dir, name="ml_project_2"):
    """Call before training so epoch messages are persisted in training.log."""
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)
    logger.propagate = False
    target = (output / "training.log").resolve()
    if not any(isinstance(h, logging.FileHandler) and Path(h.baseFilename) == target for h in logger.handlers):
        handler = logging.FileHandler(target, mode="a", encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
        logger.addHandler(handler)
    if not any(getattr(h, "_mlp2_stream", False) for h in logger.handlers):
        handler = logging.StreamHandler()
        handler._mlp2_stream = True
        handler.setFormatter(logging.Formatter("%(levelname)s | %(message)s"))
        logger.addHandler(handler)
    return logger

def box_iou(a, b):
    if len(a) != 4 or len(b) != 4:
        raise ValueError("Boxes must be [x_min, y_min, x_max, y_max].")
    ax1, ay1, ax2, ay2 = map(float, a)
    bx1, by1, bx2, by2 = map(float, b)
    if not all(math.isfinite(v) for v in (ax1, ay1, ax2, ay2, bx1, by1, bx2, by2)):
        raise ValueError("Box coordinates must be finite.")
    inter = max(0, min(ax2, bx2) - max(ax1, bx1)) * max(0, min(ay2, by2) - max(ay1, by1))
    area_a = max(0, ax2-ax1) * max(0, ay2-ay1)
    area_b = max(0, bx2-bx1) * max(0, by2-by1)
    union = area_a + area_b - inter
    return inter / union if union > 0 else 0.0

def match_image_detections(image_id, ground_truth, predictions, class_names, iou_threshold=0.5):
    """Greedy class-agnostic IoU matching; unmatched GT/predictions become FN/FP."""
    if not 0 < iou_threshold <= 1:
        raise ValueError("iou_threshold must be in (0, 1].")
    def label(item):
        key = int(item["class_id"])
        if key not in class_names:
            raise ValueError(f"Unknown class ID: {key}")
        return str(class_names[key])
    candidates = sorted(
        ((box_iou(g["bbox"], p["bbox"]), gi, pi)
         for gi, g in enumerate(ground_truth)
         for pi, p in enumerate(predictions)
         if box_iou(g["bbox"], p["bbox"]) >= iou_threshold),
        reverse=True,
    )
    used_g, used_p, rows = set(), set(), []
    for overlap, gi, pi in candidates:
        if gi in used_g or pi in used_p:
            continue
        g, p = ground_truth[gi], predictions[pi]
        used_g.add(gi); used_p.add(pi)
        rows.append(dict(image_id=str(image_id), gt_class=label(g), pred_class=label(p),
                         confidence=float(p.get("score", 0)), iou=float(overlap), status="matched",
                         gt_bbox=list(map(float, g["bbox"])), pred_bbox=list(map(float, p["bbox"]))))
    for gi, g in enumerate(ground_truth):
        if gi not in used_g:
            rows.append(dict(image_id=str(image_id), gt_class=label(g), pred_class=BACKGROUND,
                             confidence="", iou=0.0, status="false_negative",
                             gt_bbox=list(map(float, g["bbox"])), pred_bbox=""))
    for pi, p in enumerate(predictions):
        if pi not in used_p:
            rows.append(dict(image_id=str(image_id), gt_class=BACKGROUND, pred_class=label(p),
                             confidence=float(p.get("score", 0)), iou=0.0, status="false_positive",
                             gt_bbox="", pred_bbox=list(map(float, p["bbox"]))))
    return rows

def match_dataset_detections(samples, class_names, iou_threshold=0.5):
    rows = []
    for sample in samples:
        rows.extend(match_image_detections(sample["image_id"], sample["ground_truth"],
                                           sample["predictions"], class_names, iou_threshold))
    return rows

def _write_csv(path, rows, fields=None):
    rows = list(rows)
    fields = list(fields or (rows[0].keys() if rows else []))
    if not fields:
        raise ValueError(f"No rows/columns supplied for {path.name}.")
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: json.dumps(v) if isinstance(v, (list, dict)) else v
                             for k, v in row.items()})

def _classification_report(rows, class_labels):
    labels = list(class_labels) + [BACKGROUND]
    index = {name: i for i, name in enumerate(labels)}
    matrix = [[0 for _ in labels] for _ in labels]
    for row in rows:
        actual, predicted = str(row["gt_class"]), str(row["pred_class"])
        if actual not in index or predicted not in index:
            raise ValueError(f"Unknown class in prediction row: {actual}, {predicted}")
        matrix[index[actual]][index[predicted]] += 1
    lines = [
        "Object-detection class report (greedy class-agnostic IoU matching)",
        "Background represents unmatched ground-truth objects (FN) and predictions (FP).",
        "This diagnostic report is not AP/mAP; use the detector evaluator for AP/mAP.",
        "",
        f"{'class':<22}{'precision':>12}{'recall':>12}{'f1-score':>12}{'support':>12}",
    ]
    for name in labels:
        i = index[name]; tp = matrix[i][i]
        support = sum(matrix[i])
        predicted = sum(matrix[r][i] for r in range(len(labels)))
        precision = tp / predicted if predicted else 0.0
        recall = tp / support if support else 0.0
        f1 = 2*precision*recall/(precision+recall) if precision+recall else 0.0
        lines.append(f"{name:<22}{precision:>12.4f}{recall:>12.4f}{f1:>12.4f}{support:>12d}")
    return "\n".join(lines) + "\n", matrix

def _plot_confusion(path, matrix, labels):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(max(6, len(labels)*1.1), max(5, len(labels)*0.9)))
    image = ax.imshow(matrix, interpolation="nearest")
    fig.colorbar(image, ax=ax)
    ax.set(xticks=range(len(labels)), yticks=range(len(labels)), xticklabels=labels,
           yticklabels=labels, xlabel="Predicted class", ylabel="Ground-truth class",
           title="Detection confusion matrix (IoU matched; background included)")
    plt.setp(ax.get_xticklabels(), rotation=35, ha="right", rotation_mode="anchor")
    threshold = max((max(row) for row in matrix), default=0) / 2
    for i, row in enumerate(matrix):
        for j, value in enumerate(row):
            ax.text(j, i, str(value), ha="center", va="center",
                    color="white" if value > threshold else "black")
    fig.tight_layout(); fig.savefig(path, dpi=160); plt.close(fig)

def _plot_history(path, history):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    if not history:
        raise ValueError("training_history is empty.")
    x_key = "epoch" if "epoch" in history[0] else None
    x = [r[x_key] for r in history] if x_key else list(range(1, len(history)+1))
    keys = [k for k in history[0] if k != x_key and any(
        isinstance(r.get(k), (int, float)) and math.isfinite(float(r[k])) for r in history)]
    if not keys:
        raise ValueError("No numeric metric columns in training_history.")
    fig, ax = plt.subplots(figsize=(9, 5))
    for key in keys:
        ax.plot(x, [r.get(key, float("nan")) for r in history], label=key)
    ax.set(xlabel=x_key or "step", ylabel="value", title="Training history")
    ax.grid(True, alpha=0.25); ax.legend(); fig.tight_layout()
    fig.savefig(path, dpi=160); plt.close(fig)

def save_experiment_artifacts(output_dir, *, metrics, training_history, prediction_rows,
                              class_names, run_metadata=None):
    """Write the seven requested artifacts from actual training/evaluation outputs."""
    output = Path(output_dir); output.mkdir(parents=True, exist_ok=True)
    if not metrics or not training_history or not prediction_rows:
        raise ValueError("Real metrics, training_history and prediction_rows are all required.")
    class_labels = [str(class_names[k]) for k in sorted(class_names)]
    if len(set(class_labels)) != len(class_labels):
        raise ValueError("Class display names must be unique.")
    payload = {
        "schema_version": "1.0",
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "dataset": "MIO-TCD Localization",
        "task": "object_detection",
        "class_names": {str(k): str(v) for k, v in class_names.items()},
        "metrics": dict(metrics), "metadata": dict(run_metadata or {}),
    }
    (output/"metrics.json").write_text(json.dumps(payload, indent=2, default=_json_default,
                                                   allow_nan=False)+"\n", encoding="utf-8")
    _write_csv(output/"training_history.csv", training_history)
    _write_csv(output/"predictions.csv", prediction_rows, FIELDS)
    report, matrix = _classification_report(prediction_rows, class_labels)
    (output/"classification_report.txt").write_text(report, encoding="utf-8")
    _plot_confusion(output/"confusion_matrix.png", matrix, class_labels+[BACKGROUND])
    _plot_history(output/"training_curves.png", training_history)
    logger = configure_training_logger(output)
    logger.info("Generated MIO-TCD experiment artifacts; %d object-level records.", len(prediction_rows))
    return output
