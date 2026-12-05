import tempfile
import unittest
from pathlib import Path

from PIL import Image

from ml.data.mio_tcd.audit import audit_annotations, load_annotations


class MioTcdAuditTests(unittest.TestCase):
    def test_full_image_bounds_and_zero_area_are_reported(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            Image.new("RGB", (20, 10)).save(root / "0001.jpg")
            csv_path = root / "gt.csv"
            csv_path.write_text(
                "image_id,class,xmin,ymin,xmax,ymax\n"
                "0001,car,0,0,20,10\n"
                "0001,car,2,2,2,5\n"
                "0001,bus,0,0,21,5\n", encoding="utf-8")
            rows = load_annotations(csv_path)
            audited, summary = audit_annotations(rows, root)
            self.assertEqual(summary["annotation_rows"], 3)
            self.assertEqual(summary["valid_annotation_rows"], 1)
            self.assertEqual(summary["invalid_annotation_rows"], 2)
            self.assertIn("zero_or_negative_area", audited[1]["reason_codes"])
            self.assertIn("out_of_bounds", audited[2]["reason_codes"])

    def test_missing_image_is_not_silently_dropped(self):
        with tempfile.TemporaryDirectory() as tmp:
            rows = [{"image_id":"missing", "class":"car", "xmin":0.0,
                     "ymin":0.0, "xmax":1.0, "ymax":1.0}]
            audited, summary = audit_annotations(rows, tmp)
            self.assertEqual(summary["unresolved_image_ids"], 1)
            self.assertEqual(audited[0]["status"], "invalid")
            self.assertIn("missing_or_ambiguous_image", audited[0]["reason_codes"])

    def test_duplicate_filename_is_ambiguous(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "train").mkdir()
            (root / "test").mkdir()
            Image.new("RGB", (20, 10)).save(root / "train" / "0001.jpg")
            Image.new("RGB", (20, 10)).save(root / "test" / "0001.jpg")
            rows = [{"image_id":"0001", "class":"car", "xmin":0.0,
                     "ymin":0.0, "xmax":5.0, "ymax":5.0}]
            audited, summary = audit_annotations(rows, root)
            self.assertEqual(summary["image_files_discovered"], 2)
            self.assertEqual(summary["unresolved_image_ids"], 1)
            self.assertEqual(audited[0]["status"], "invalid")
            self.assertIn("missing_or_ambiguous_image", audited[0]["reason_codes"])


if __name__ == "__main__":
    unittest.main()
