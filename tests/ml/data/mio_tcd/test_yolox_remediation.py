"""Regression tests for PR #30 remediation findings and edge cases."""
import unittest, tempfile, csv, json
from types import SimpleNamespace
from pathlib import Path
import numpy as np
from PIL import Image
try:
    import torch
except ImportError:
    torch = None
try:
    from yolox.exp import get_exp
    from yolox.models.yolo_head import YOLOXHead
    YOLOX_AVAILABLE = True
except ImportError:
    get_exp = YOLOXHead = None
    YOLOX_AVAILABLE = False
from ml.data.mio_tcd.audit import audit_annotations, load_annotations
from ml.data.mio_tcd.yolox_adapter import MioTCDYOLOXDataset
from ml.data.mio_tcd.yolox_ignore import (
    IgnoreAwareYOLOXHead, attach_ignore_aware_yolox_s_head,
    build_anchor_ignore_mask, select_smoke_samples,
)
MAPPING = {
    "target_classes": ["car", "motorcycle", "bus", "truck"],
    "source_to_target": {"car":"car","motorcycle":"motorcycle","bus":"bus",
        "pickup_truck":"truck","articulated_truck":"truck","single_unit_truck":"truck",
        "work_van":"truck","motorized_vehicle":None,"pedestrian":None,
        "bicycle":None,"non-motorized_vehicle":None},
    "class_ids": {"car":0,"motorcycle":1,"bus":2,"truck":3},
}
FIELDS = ["image_id","image_path","car_count","motorcycle_count","bus_count","truck_count",
          "source_annotation_count","invalid_annotation_count","target_object_count",
          "has_target_objects","split"]


class ManifestReconciliationTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.root=Path(self.temp.name)
        (self.root/"train").mkdir()
        for image_id in ("00000001","00000002","00000003"):
            Image.new("RGB",(100,50),(120,80,40)).save(self.root/f"train/{image_id}.jpg")
        self.mapping=self.root/"mapping.json"; self.mapping.write_text(json.dumps(MAPPING))
        self.manifest=self.root/"manifest.csv"
        rows=[
            ["00000001","train/00000001.jpg",1,0,0,1,3,0,2,"True","train"],
            ["00000002","train/00000002.jpg",0,0,0,0,1,0,0,"False","train"],
            ["00000003","train/00000003.jpg",0,1,0,0,1,0,1,"True","validation"]]
        with self.manifest.open("w",newline="") as f:
            w=csv.writer(f); w.writerow(FIELDS); w.writerows(rows)
        self.annotations=self.root/"gt_train.csv"; self.write_annotations()
    def tearDown(self): self.temp.cleanup()
    def write_annotations(self):
        self.annotations.write_text(
            "00000001,car,10,10,30,30\n00000001,pedestrian,40,10,60,30\n"
            "00000001,pickup_truck,5,5,25,20\n00000002,bicycle,20,10,40,30\n"
            "00000003,motorcycle,10,5,25,25\n")
    def dataset(self,size=(100,100)):
        return MioTCDYOLOXDataset(self.root,self.annotations,self.manifest,self.mapping,
                                  split="train",input_size=size)
    def test_invalid_ignored_source_row_is_counted_in_manifest(self):
        self.annotations.write_text(
            "00000001,car,10,10,30,30\n00000001,pedestrian,40,10,40,30\n"
            "00000001,pickup_truck,5,5,25,20\n00000002,bicycle,20,10,40,30\n"
            "00000003,motorcycle,10,5,25,25\n")
        self.manifest.write_text(self.manifest.read_text().replace(",3,0,2,True,train",",3,1,2,True,train"))
        _,summary=audit_annotations(load_annotations(self.annotations),self.root)
        sample=self.dataset()[0]
        self.assertEqual(summary["invalid_annotation_rows"],1)
        self.assertEqual(sample["invalid_annotation_count"],1)
        self.assertEqual(sample["targets"].shape,(2,5))
    def test_duplicate_rows_match_audit_and_adapter_invalid_counts(self):
        self.annotations.write_text(
            "00000001,car,10,10,30,30\n00000001,car,10,10,30,30\n"
            "00000001,pedestrian,40,10,60,30\n00000002,bicycle,20,10,40,30\n"
            "00000003,motorcycle,10,5,25,25\n")
        self.manifest.write_text(self.manifest.read_text().replace(",1,0,0,1,3,0,2,True,train",",1,0,0,0,3,1,1,True,train"))
        _,summary=audit_annotations(load_annotations(self.annotations),self.root)
        sample=self.dataset()[0]
        self.assertEqual(summary["reason_counts"]["duplicate_annotation"],1)
        self.assertEqual(sample["invalid_annotation_count"],1)
        self.assertEqual(sample["targets"].shape,(1,5))
    def test_downscaled_image_preserves_target_ignore_alignment(self):
        sample=self.dataset((25,50))[0]
        self.assertAlmostEqual(sample["resize_ratio"],0.5)
        np.testing.assert_allclose(sample["targets"][0,1:],[10,10,10,10])
        np.testing.assert_allclose(sample["ignore_boxes"],[[20,5,30,15]])


@unittest.skipIf(torch is None,"PyTorch missing in lightweight CI")
class AnchorMaskEdgeTests(unittest.TestCase):
    def test_multilevel_grid_and_batch_specific_masks(self):
        mask=build_anchor_ignore_mask(
            [torch.tensor([[0.,1.]]),torch.tensor([[0.]])],
            [torch.tensor([[0.,0.]]),torch.tensor([[0.]])],
            [torch.tensor([[8.,8.]]),torch.tensor([[16.]])],
            [torch.tensor([[3.,0.,13.,8.]]),torch.tensor([[7.,0.,9.,16.]])])
        self.assertEqual(mask.tolist(),[[True,True,False],[False,False,True]])
    def test_tiny_box_without_anchor_centres_masks_nothing(self):
        mask=build_anchor_ignore_mask([torch.tensor([[0.]])],[torch.tensor([[0.]])],
            [torch.tensor([[8.]])],[torch.tensor([[1.,1.,2.,2.]])])
        self.assertEqual(mask.tolist(),[[False]])
    def test_box_edges_are_exclusive(self):
        mask=build_anchor_ignore_mask([torch.tensor([[0.,1.,2.,3.]])],
            [torch.tensor([[0.,0.,0.,0.]])],[torch.tensor([[8.,8.,8.,8.]])],
            [torch.tensor([[4.,0.,28.,8.]])])
        self.assertEqual(mask.tolist(),[[False,True,True,False]])


class SmokeSampleSelectionTests(unittest.TestCase):
    def test_selects_distinct_positive_and_ignored_samples_deterministically(self):
        samples=[{"image_id":"a","targets":[1],"ignore_boxes":[]},
                 {"image_id":"b","targets":[],"ignore_boxes":[1]},
                 {"image_id":"c","targets":[],"ignore_boxes":[]}]
        class Dataset:
            def __len__(self): return len(samples)
            def __getitem__(self,i): return samples[i]
        expected=["a","b","c"]
        self.assertEqual([s["image_id"] for s in select_smoke_samples(Dataset(),3)],expected)
        self.assertEqual([s["image_id"] for s in select_smoke_samples(Dataset(),3)],expected)
    def test_requires_both_sample_types(self):
        samples=[{"image_id":"a","targets":[1],"ignore_boxes":[]},
                 {"image_id":"b","targets":[],"ignore_boxes":[]}]
        class Dataset:
            def __len__(self): return len(samples)
            def __getitem__(self,i): return samples[i]
        with self.assertRaisesRegex(ValueError,"both a positive and ignored"):
            select_smoke_samples(Dataset(),2)


@unittest.skipUnless(YOLOX_AVAILABLE,"Pinned YOLOX installed in integration CI")
class PinnedYOLOXLossTests(unittest.TestCase):
    @staticmethod
    def make_head():
        head=IgnoreAwareYOLOXHead(num_classes=4,width=0.0625,strides=[8],
                                  in_channels=[256],act="silu",depthwise=False)
        def assign(batch_idx,num_gt,total_num_anchors,gt_boxes,gt_classes,*args,**kwargs):
            fg=torch.zeros(total_num_anchors,dtype=torch.bool); fg[0]=True
            return gt_classes[:1].long(),fg,torch.tensor([0.7]),torch.tensor([0]),1
        head.get_assignments=assign
        return head
    def test_only_negative_objectness_changes_and_criterion_is_restored(self):
        head=self.make_head(); imgs=torch.zeros((1,3,24,24))
        labels=torch.tensor([[[1.,12.,4.,8.,8.]]]); outputs=torch.zeros((1,3,9)); outputs[:,:,0]=12.; outputs[:,:,1]=4.; outputs[:,:,2]=8.; outputs[:,:,3]=8.; outputs.requires_grad_()
        x=[torch.tensor([[0.,1.,2.]])]; y=[torch.tensor([[0.,0.,0.]])]
        strides=[torch.tensor([[8.,8.,8.]])]; original=head.bcewithlog_loss
        baseline=head.get_losses(imgs,x,y,strides,labels,outputs,[],outputs.dtype)
        head.set_ignore_boxes([torch.tensor([[3.,0.,13.,8.]])])
        masked=head.get_losses(imgs,x,y,strides,labels,outputs,[],outputs.dtype)
        self.assertIs(head.bcewithlog_loss,original); self.assertIsNone(head._ignore_boxes)
        self.assertLess(float(masked[2]),float(baseline[2]))
        self.assertAlmostEqual(float(masked[1]),float(baseline[1]),places=6)
        self.assertAlmostEqual(float(masked[3]),float(baseline[3]),places=6)
        masked[0].backward()
        self.assertNotEqual(float(outputs.grad[0,0,4]),0.)
        self.assertEqual(float(outputs.grad[0,1,4]),0.)
    def test_criterion_restored_when_upstream_loss_raises(self):
        head=self.make_head()
        head.get_assignments=lambda *a,**k: (_ for _ in ()).throw(ValueError("forced failure"))
        original=head.bcewithlog_loss; head.set_ignore_boxes([torch.tensor([[3.,0.,13.,8.]])])
        with self.assertRaisesRegex(ValueError,"forced failure"):
            head.get_losses(torch.zeros((1,3,24,24)),[torch.tensor([[0.,1.,2.]])],
                [torch.tensor([[0.,0.,0.]])],[torch.tensor([[8.,8.,8.]])],
                torch.tensor([[[1.,12.,4.,8.,8.]]]),torch.zeros((1,3,9)),[],torch.float32)
        self.assertIs(head.bcewithlog_loss,original); self.assertIsNone(head._ignore_boxes)
    def test_yolox_s_replacement_uses_derived_architecture_and_parameter_count(self):
        exp=get_exp(None,"yolox-s"); exp.num_classes=4; model=exp.get_model()
        before=sum(p.numel() for p in model.head.parameters())
        model=attach_ignore_aware_yolox_s_head(model,exp)
        self.assertEqual(model.head.num_classes,4)
        self.assertEqual(sum(p.numel() for p in model.head.parameters()),before)
        self.assertEqual(model.head.use_l1,False)
        self.assertTrue(all(
            module.eps == 1e-3 and module.momentum == 0.03
            for module in model.head.modules() if isinstance(module,torch.nn.BatchNorm2d)
        ))
    def test_unsupported_model_metadata_is_rejected(self):
        exp=get_exp(None,"yolox-s"); exp.num_classes=4
        head=YOLOXHead(num_classes=4,width=0.5,in_channels=[256,512,1024])
        model=SimpleNamespace(head=head,backbone=SimpleNamespace())
        with self.assertRaisesRegex(ValueError,"channels/width"):
            attach_ignore_aware_yolox_s_head(model,exp)


if __name__=="__main__": unittest.main()
