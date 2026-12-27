from __future__ import annotations

import csv
from fractions import Fraction
from pathlib import Path
import tempfile
import unittest

import numpy as np

from assignment_records import (ARMS, DAY, FIELDS, N, ORIENTATION, RESULTS, check_homogeneous, groups, panel,
                                sample, scale)


class AssignmentRecordTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with (RESULTS/"TA01/primary-trio.csv").open(newline="", encoding="utf-8") as src:
            cls.row = next(csv.DictReader(src))

    def test_denominators(self):
        self.assertEqual(len(set(FIELDS)), 45)
        self.assertEqual(len(ORIENTATION), 45)
        self.assertEqual(scale("tir",32), Fraction(100,N*32))
        self.assertEqual(scale("d2_tir",16), Fraction(100,DAY*16))
        self.assertEqual(scale("edits",32), Fraction(1,32))
        self.assertEqual(scale("rescues",16), Fraction(1,16))
        self.assertEqual(list(ORIENTATION).count(-1), 12)

    def test_incomplete_or_rounded_measurements_are_refused(self):
        sample(self.row)
        for field, raw in [("plasma_tir","11.11111"), ("d2_tir","1.11111"),
                           ("coverage","99.9"), ("rescues","1729"), ("plasma_coverage","0"),
                           ("stimuli","bad"), ("edits","1.1")]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                sample({**self.row,field:raw})

    def test_only_complete_cohorts(self):
        self.assertRaises(ValueError,groups,"validation")
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)/"TA01"
            folder.mkdir()
            path = folder/"primary-adapt-ablation.csv"
            with path.open("w",newline="",encoding="utf-8") as dst:
                w = csv.DictWriter(dst,fieldnames=self.row.keys())
                w.writeheader()
                w.writerow({**self.row,"arm":"adapt"})
            with self.assertRaisesRegex(ValueError,"incomplete set"):
                panel("primary",Path(work))
            with path.open("a",newline="",encoding="utf-8") as dst:
                csv.DictWriter(dst,fieldnames=self.row.keys()).writerow({**self.row,"arm":"adapt"})
            with self.assertRaisesRegex(ValueError,"duplicate"):
                panel("primary",Path(work))

    def test_all_reference_differences(self):
        data, hashes = panel("primary")
        self.assertEqual(data.shape,(8,4,8,45))
        self.assertFalse(np.any(data[:,:,0,:]))
        self.assertEqual(list(check_homogeneous("primary",data,hashes).values()),[12,12,12,10,10,12,12])
        self.assertEqual(len(hashes),21)
        with self.assertRaises(ValueError):
            check_homogeneous("primary",data[:,:-1],{})
        for metric in ("tir","plasma_tbr70","d2_tir","edits"):
            different = data.copy()
            slot = next(i for i, key in enumerate(FIELDS) if key[-1] == metric)
            different[0,0,ARMS.index("adapt"),slot] += 1
            with self.subTest(metric=metric), self.assertRaisesRegex(ValueError,"differing"):
                check_homogeneous("primary",different,{})


if __name__ == "__main__":
    unittest.main()
