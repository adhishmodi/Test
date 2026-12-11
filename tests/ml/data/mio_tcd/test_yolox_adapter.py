"""Fixture tests for the MIO-TCD YOLOX adapter and ignore-region loss."""
import csv
import json
import tempfile
import unittest

try:
    import torch as _torch
except ImportError:  # Lightweight CI may omit the ML framework.
    _torch = None
from pathlib import Path

import numpy as np
from PIL import Image

from ml.data.mio_tcd.yolox_adapter import MioTCDYOLOXDataset
from ml.data.mio_tcd.yolox_ignore import _IgnoreMaskedBCE, build_anchor_ignore_mask

MAPPING = {
    "target_classes": ["car", "motorcycle", "bus", "truck"],
    "source_to_target": {
        "car": "car", "motorcycle": "motorcycle", "bus": "bus",
        "pickup_truck": "truck", "articulated_truck": "truck",
        "single_unit_truck": "truck", "work_van": "truck",
        "motorized_vehicle": None, "pedestrian": None,
        "bicycle": None, "non-motorized_vehicle": None,
    },
    "class_ids": {"car": 0, "motorcycle": 1, "bus": 2, "truck": 3},
}
FIELDS = [
    "image_id", "image_path", "car_count", "motorcycle_count", "bus_count",
    "truck_count", "source_annotation_count", "invalid_annotation_count",
    "target_object_count", "has_target_objects", "split",
]


class AdapterTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        (self.root / "train").mkdir()
        for image_id in ("00000001", "00000002", "00000003"):
            Image.new("RGB", (100, 50), (120, 80, 40)).save(
                self.root / f"train/{image_id}.jpg"
            )
        self.mapping = self.root / "mapping.json"
        self.mapping.write_text(json.dumps(MAPPING), encoding="utf-8")
        self.manifest = self.root / "image_split_manifest.csv"
        rows = [
            ["00000001", "train/00000001.jpg", 1, 0, 0, 1, 3, 0, 2, "True", "train"],
            ["00000002", "train/00000002.jpg", 0, 0, 0, 0, 1, 0, 0, "False", "train"],
            ["00000003", "train/00000003.jpg", 0, 1, 0, 0, 1, 0, 1, "True", "validation"],
        ]
        with self.manifest.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(FIELDS)
            writer.writerows(rows)
        self.annotations = self.root / "gt_train.csv"
        self.annotations.write_text(
            "00000001,car,10,10,30,30\n"
            "00000001,pedestrian,40,10,60,30\n"
            "00000001,pickup_truck,5,5,25,20\n"
            "00000002,bicycle,20,10,40,30\n"
            "00000003,motorcycle,10,5,25,25\n",
            encoding="utf-8",
        )

    def tearDown(self):
        self.temp.cleanup()

    def dataset(self):
        return MioTCDYOLOXDataset(
            self.root, self.annotations, self.manifest, self.mapping,
            split="train", input_size=(100, 100),
        )

    def test_targets_and_ignored_boxes_use_same_resize_geometry(self):
        sample = self.dataset()[0]
        self.assertEqual(sample["image"].shape, (3, 100, 100))
        self.assertEqual(sample["targets"][:, 0].tolist(), [0.0, 3.0])
        np.testing.assert_allclose(sample["targets"][0, 1:], [20, 20, 20, 20])
        np.testing.assert_allclose(sample["ignore_boxes"], [[40, 10, 60, 30]])

    def test_zero_target_image_is_kept(self):
        sample = self.dataset()[1]
        self.assertEqual(sample["targets"].shape, (0, 5))
        np.testing.assert_allclose(sample["ignore_boxes"], [[20, 10, 40, 30]])

    @unittest.skipIf(_torch is None, "PyTorch is not installed in lightweight CI")
    def test_zero_target_batch_collates(self):
        sample = self.dataset()[1]
        batch = self.dataset().collate_fn([sample])
        self.assertEqual(tuple(batch["targets"].shape), (1, 1, 5))
        self.assertEqual(int(batch["targets"].count_nonzero()), 0)

    def test_split_filtering(self):
        dataset = self.dataset()
        self.assertEqual(len(dataset), 2)
        self.assertEqual(dataset[1]["image_id"], "00000002")

    def test_invalid_mapped_annotation_is_reconciled(self):
        text = self.manifest.read_text().replace(
            ",1,0,0,1,3,0,2,True,train",
            ",1,0,0,0,3,1,1,True,train",
        )
        self.manifest.write_text(text)
        self.annotations.write_text(
            "00000001,car,10,10,30,30\n"
            "00000001,pedestrian,40,10,60,30\n"
            "00000001,pickup_truck,5,5,5,20\n"
            "00000002,bicycle,20,10,40,30\n"
            "00000003,motorcycle,10,5,25,25\n",
            encoding="utf-8",
        )
        sample = self.dataset()[0]
        self.assertEqual(sample["invalid_annotation_count"], 1)
        self.assertEqual(sample["targets"].shape, (1, 5))

    def test_unknown_class_in_another_partition_is_fatal(self):
        self.annotations.write_text(
            "00000001,car,10,10,30,30\n"
            "00000001,pedestrian,40,10,60,30\n"
            "00000001,pickup_truck,5,5,25,20\n"
            "00000002,bicycle,20,10,40,30\n"
            "00000003,unknown_vehicle,10,5,25,25\n",
            encoding="utf-8",
        )
        with self.assertRaisesRegex(ValueError, "Unknown source class"):
            self.dataset()

    def test_path_traversal_is_rejected(self):
        self.manifest.write_text(
            self.manifest.read_text().replace("train/00000001.jpg", "../outside.jpg", 1)
        )
        with self.assertRaisesRegex(ValueError, "Unsafe dataset-relative"):
            self.dataset()


@unittest.skipIf(_torch is None, "PyTorch is not installed in lightweight CI")
class IgnoreLossTests(unittest.TestCase):
    def test_anchor_centres_strictly_inside_boxes_are_masked(self):
        import torch
        mask = build_anchor_ignore_mask(
            [torch.tensor([[0.0, 1.0, 2.0]])],
            [torch.tensor([[0.0, 0.0, 0.0]])],
            [torch.tensor([[8.0, 8.0, 8.0]])],
            [torch.tensor([[10.0, 0.0, 18.0, 8.0]])],
        )
        self.assertEqual(mask.tolist(), [[False, True, False]])

    def test_box_edges_are_not_inside(self):
        import torch
        mask = build_anchor_ignore_mask(
            [torch.tensor([[0.0, 1.0]])],
            [torch.tensor([[0.0, 0.0]])],
            [torch.tensor([[8.0, 8.0]])],
            [torch.tensor([[4.0, 0.0, 12.0, 8.0]])],
        )
        self.assertEqual(mask.tolist(), [[False, False]])

    def test_only_negative_objectness_is_masked_and_gradient_is_zero(self):
        import torch
        criterion = torch.nn.BCEWithLogitsLoss(reduction="none")
        wrapper = _IgnoreMaskedBCE(criterion, torch.tensor([[True, False]]))
        logits = torch.zeros((2, 1), requires_grad=True)
        losses = wrapper(logits, torch.zeros((2, 1)))
        self.assertEqual(float(losses[0]), 0.0)
        self.assertGreater(float(losses[1]), 0.0)
        losses.sum().backward()
        self.assertEqual(float(logits.grad[0]), 0.0)
        self.assertNotEqual(float(logits.grad[1]), 0.0)
        positive_wrapper = _IgnoreMaskedBCE(criterion, torch.tensor([[True, False]]))
        positive = positive_wrapper(torch.zeros((2, 1)), torch.tensor([[1.0], [0.0]]))
        self.assertGreater(float(positive[0]), 0.0)

    def test_classification_bce_is_unchanged(self):
        import torch
        wrapper = _IgnoreMaskedBCE(
            torch.nn.BCEWithLogitsLoss(reduction="none"),
            torch.tensor([[True, False]]),
        )
        # The pinned loss calls objectness BCE before foreground classification.
        wrapper(torch.zeros((2, 1)), torch.zeros((2, 1)))
        losses = wrapper(torch.zeros((1, 4)), torch.ones((1, 4)))
        self.assertTrue(bool(torch.all(losses > 0).item()))

    def test_invalid_ignore_box_is_rejected(self):
        import torch
        with self.assertRaisesRegex(ValueError, "positive width"):
            build_anchor_ignore_mask(
                [torch.tensor([[0.0]])], [torch.tensor([[0.0]])],
                [torch.tensor([[8.0]])],
                [torch.tensor([[4.0, 4.0, 4.0, 8.0]])],
            )


if __name__ == "__main__":
    unittest.main()
