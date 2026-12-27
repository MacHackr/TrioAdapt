"""Offline test cases for the publication inventory. Never write into the repository."""
from dataclasses import replace
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from app_data import DESTINATION, FAMILIES
from original_replay import matrix
from reference_index import (GROUPS, NAME, RESULTS, digest, paired, projections, published, seal)


class ReferenceIndexTests(TestCase):
    @classmethod
    def setUpClass(cls):
        location, planned = matrix("pilot", "trio")
        cls.jobs = [planned[k] for k in (0,1,20,21)]
        data = (RESULTS/location).read_text().splitlines()
        cls.header = data[0]
        cls.lines = [data[k] for k in (1,2,21,22)]

    @classmethod
    def body(cls, rows):
        return ("\n".join([cls.header,*[cls.lines[i] for i in rows]])+"\n").encode()

    def test_locked_scope(self):
        self.assertEqual(len(set(GROUPS)), 12)
        self.assertEqual(sum(len(matrix(*entry)[1]) for entry in GROUPS), 1856)
        self.assertEqual(sum(len(matrix(p,"trio")[1]) for p in FAMILIES), 1016)

    def test_no_inference_from_a_partial_table(self):
        with TemporaryDirectory() as work:
            folder, name = Path(work), Path("record.csv")
            partial = folder/"record.partial.csv"
            state, rows = published(folder,name,self.jobs)
            self.assertEqual((state["state"], rows), ("pending",{}))
            for bad in ([],[0],[0,1,2],[0,0],[1,0],[2,3],[0,1,2,3,3]):
                with self.subTest(bad=bad):
                    partial.write_bytes(self.body(bad))
                    self.assertRaises(ValueError,published,folder,name,self.jobs)
            for good in ([0,1],[0,1,2,3]):
                partial.write_bytes(self.body(good))
                state, rows = published(folder,name,self.jobs)
                self.assertEqual(state["state"],"partial")
                self.assertEqual(state["table_sha256"],digest(self.body(good)))
                self.assertEqual(list(rows),self.jobs[:len(good)])
            (folder/name).write_bytes(self.body(range(4)))
            self.assertRaises(ValueError,published,folder,name,self.jobs)

    def test_final_requires_full_matrix(self):
        with TemporaryDirectory() as work:
            folder, name = Path(work), Path("record.csv")
            (folder/name).write_bytes(self.body([0,1]))
            self.assertRaises(ValueError,published,folder,name,self.jobs)
            (folder/name).write_bytes(self.body([0,1,2,3]))
            state, ref = published(folder,name,self.jobs)
            self.assertEqual((state["state"],list(ref)),("complete",self.jobs))
            peers = {replace(c,arm="adapt"):r for c,r in ref.items()}
            paired(ref,peers,["adapt"])
            self.assertRaises(ValueError,paired,ref,peers,["adapt","ablation"])
            key = next(iter(peers))
            peers[key] = dict(peers[key],stimuli="f"*64)
            self.assertRaises(ValueError,paired,ref,peers,["adapt"])

    def test_device_resource_is_independently_decoded(self):
        path, planned = matrix("primary","trio")
        _, history = published(RESULTS,path,planned)
        reference = {c:history[c] for c in planned[:10]}
        name = "TA01-3-4101.json"
        with TemporaryDirectory() as work:
            root = Path(work)
            self.assertRaises(ValueError,projections,"primary",reference,root)
            data = (DESTINATION/name).read_bytes()
            (root/name).write_bytes(data)
            self.assertEqual(projections("primary",reference,root),
                             {name:dict(readouts=10,sha256=digest(data))})
            self.assertRaises(ValueError,projections,"primary",dict(list(reference.items())[:-1]),root)
            altered = json.loads(data)
            altered["cases"]["up-fixed"]["sha256"] = "0"*64
            (root/name).write_text(json.dumps(altered))
            self.assertRaises(ValueError,projections,"primary",reference,root)

    def test_manifest_cannot_be_written_early_or_overwritten(self):
        with TemporaryDirectory() as work:
            folder = Path(work)
            for state in ("partial","pending"):
                self.assertRaises(ValueError,seal,dict(groups=[dict(state=state)]),folder,True)
            self.assertFalse((folder/NAME).exists())
            self.assertRaises(ValueError,seal,dict(groups=[]),folder,True)
            self.assertRaises(ValueError,seal,dict(groups=[dict(state="complete")]),folder,True)
            complete = dict(groups=[dict(state="complete",plan=p,arm=a) for p,a in GROUPS])
            data = seal(complete,folder,True)
            self.assertEqual(seal(complete,folder),data)
            self.assertRaises(ValueError,seal,dict(complete,unknown=1),folder,True)
            self.assertRaises(ValueError,seal,dict(complete,unknown=1),folder,False)
            self.assertEqual((folder/NAME).read_bytes(),data)
