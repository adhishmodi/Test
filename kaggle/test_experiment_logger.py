import tempfile
import unittest
from pathlib import Path

from experiment_logger import match_dataset_detections, save_experiment_artifacts

CLASS_NAMES = {0: "car", 1: "motorcycle", 2: "bus", 3: "truck"}

class ExperimentLoggerTests(unittest.TestCase):
    def test_matching_records_true_positive_false_negative_and_false_positive(self):
        rows = match_dataset_detections([{
            "image_id": "sample-1",
            "ground_truth": [
                {"class_id": 0, "bbox": [0, 0, 10, 10]},
                {"class_id": 1, "bbox": [20, 20, 30, 30]},
            ],
            "predictions": [
                {"class_id": 0, "bbox": [0, 0, 10, 10], "score": 0.95},
                {"class_id": 2, "bbox": [40, 40, 50, 50], "score": 0.80},
            ],
        }], CLASS_NAMES)
        self.assertEqual(len(rows), 3)
        self.assertCountEqual([row["status"] for row in rows],
                              ["matched", "false_negative", "false_positive"])

    def test_exporter_writes_all_seven_artifacts(self):
        rows = match_dataset_detections([{
            "image_id": "sample-1",
            "ground_truth": [{"class_id": 0, "bbox": [0, 0, 10, 10]}],
            "predictions": [{"class_id": 0, "bbox": [0, 0, 10, 10], "score": 0.9}],
        }], CLASS_NAMES)
        with tempfile.TemporaryDirectory() as temp_dir:
            output = save_experiment_artifacts(
                temp_dir,
                metrics={"precision": 1.0, "map50": 0.9},
                training_history=[
                    {"epoch": 1, "train_loss": 2.0, "val_loss": 2.1},
                    {"epoch": 2, "train_loss": 1.0, "val_loss": 1.2},
                ],
                prediction_rows=rows,
                class_names=CLASS_NAMES,
                run_metadata={"seed": 42},
            )
            expected = {
                "metrics.json", "training_history.csv", "classification_report.txt",
                "confusion_matrix.png", "training_curves.png", "predictions.csv",
                "training.log",
            }
            self.assertTrue(expected.issubset({p.name for p in Path(output).iterdir()}))

if __name__ == "__main__":
    unittest.main()
