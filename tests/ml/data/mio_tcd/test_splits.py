"""Tests for deterministic MIO-TCD split manifest generation."""
import tempfile
import unittest
from pathlib import Path

from ml.data.mio_tcd.splits import build_split_manifest, write_split_outputs


CLASSES = ("car", "motorcycle", "bus", "truck")
POLICY = {
    "version": "2.0.0",
    "strategy": "deterministic_image_level_multilabel_stratification",
    "ratios": {"train": 0.8, "validation": 0.1, "internal_test": 0.1},
    "seed": 42,
    "expected_image_count": 20,
    "leakage_limitation": "Image-level split; related frames may cross partitions.",
}


def fixture_records():
    records = []
    for index in range(20):
        record = {
            "image_id": f"{index:08d}",
            "image_path": f"train/{index:08d}.jpg",
            "source_annotation_count": 1,
            "invalid_annotation_count": 0,
            **{f"{name}_count": 0 for name in CLASSES},
        }
        if index % 4 == 0:
            record["car_count"] = 2
        if index % 5 == 0:
            record["motorcycle_count"] = 1
        if index % 7 == 0:
            record["bus_count"] = 1
        if index % 3 == 0:
            record["truck_count"] = 1
        records.append(record)
    return records


class SplitManifestTests(unittest.TestCase):
    def test_exact_sizes_complete_membership_and_negatives(self):
        rows, summary = build_split_manifest(fixture_records(), POLICY, CLASSES)
        self.assertEqual(summary["split_counts"], {"train": 16, "validation": 2, "internal_test": 2})
        self.assertEqual(len(rows), 20)
        self.assertEqual(len({row["image_id"] for row in rows}), 20)
        self.assertEqual(sum(not row["has_target_objects"] for row in rows), summary["negative_image_count"])
        self.assertGreater(summary["negative_image_count"], 0)

    def test_deterministic_output(self):
        first, _ = build_split_manifest(fixture_records(), POLICY, CLASSES)
        second, _ = build_split_manifest(fixture_records(), POLICY, CLASSES)
        self.assertEqual(first, second)

    def test_input_order_does_not_change_output(self):
        records = fixture_records()
        first, _ = build_split_manifest(records, POLICY, CLASSES)
        second, _ = build_split_manifest(list(reversed(records)), POLICY, CLASSES)
        self.assertEqual(first, second)

    def test_duplicate_and_missing_ids_rejected(self):
        records = fixture_records()
        with self.assertRaisesRegex(ValueError, "Duplicate image_id"):
            build_split_manifest(records + [records[0]], {**POLICY, "expected_image_count": None}, CLASSES)
        with self.assertRaisesRegex(ValueError, "image_id and image_path"):
            build_split_manifest([{"image_path": "x.jpg"}], {**POLICY, "expected_image_count": None}, CLASSES)

    def test_unknown_count_type_and_absolute_path_rejected(self):
        records = fixture_records()
        records[0]["car_count"] = -1
        with self.assertRaisesRegex(ValueError, "Invalid car_count"):
            build_split_manifest(records, POLICY, CLASSES)
        records = fixture_records()
        records[0]["image_path"] = "/tmp/private.jpg"
        with self.assertRaisesRegex(ValueError, "dataset-relative"):
            build_split_manifest(records, POLICY, CLASSES)

    def test_count_drift_and_policy_validation(self):
        with self.assertRaisesRegex(ValueError, "Expected 20"):
            build_split_manifest(fixture_records()[:-1], POLICY, CLASSES)
        with self.assertRaisesRegex(ValueError, "seed must be an integer"):
            build_split_manifest(fixture_records(), {**POLICY, "seed": "42"}, CLASSES)

    def test_unknown_target_class_count_rejected(self):
        records = fixture_records()
        records[0]["pedestrian_count"] = 1
        with self.assertRaisesRegex(ValueError, "Unknown target class"):
            build_split_manifest(records, POLICY, CLASSES)

    def test_duplicate_paths_rejected(self):
        records = fixture_records()
        records[1]["image_path"] = records[0]["image_path"]
        with self.assertRaisesRegex(ValueError, "Duplicate image_path"):
            build_split_manifest(records, POLICY, CLASSES)

    def test_provenance_hashes_and_portable_outputs(self):
        rows, summary = build_split_manifest(fixture_records(), POLICY, CLASSES)
        with tempfile.TemporaryDirectory() as temp_dir:
            provenance = write_split_outputs(rows, summary, temp_dir, POLICY, {"target_classes": list(CLASSES)}, "abc123")
            self.assertEqual(provenance["manifest_rows"], 20)
            self.assertTrue((Path(temp_dir) / "image_split_manifest.csv").exists())
            self.assertTrue((Path(temp_dir) / "split_provenance.json").exists())


if __name__ == "__main__":
    unittest.main()
