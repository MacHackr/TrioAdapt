from dataclasses import replace
import unittest

from certainty import clock, prefixes
from certainty_measure import audit_earlier, daily, scan
from metrics import Case, DAY
from review_bound import HORIZONS


def record(tape, event):
    base = dict(edits=1, reviews_up=0, reviews_down=1, sha256="a"*64)
    for d in range(1, 6):
        base[f"d{d}_tir"] = tape.count(2) * 100 / DAY
        base[f"d{d}_tbr70"] = (tape.count(0)+tape.count(1)) * 100 / DAY
        base[f"d{d}_tbr54"] = tape.count(0) * 100 / DAY
    return base, {d: (event if d % 2 else "blocked", tape) for d in range(1, 6)}


class Proof(unittest.TestCase):
    def setUp(self):
        self.case = Case("combined", 3, 4101, "stable", "standard")
        self.tape = [0]*3+[2]*285
        self.base, self.data = record(self.tape, "down")
        self.base.update(edits=3, reviews_down=3)

    def test_locks(self):
        rows, clocks = daily(self.case, {self.case: self.base}, self.data, {})
        self.assertEqual([x.certain for x in clocks], [140, 1440, 140, 1440, 140])
        self.assertEqual([r["locked"] for r in rows], [0, 1, 0, 1, 0])
        self.data[2] = "down", self.tape
        with self.assertRaises(ValueError):
            daily(self.case, {self.case: self.base}, self.data, {})

    def test_counts_are_checked(self):
        scan(self.tape, False, "down", self.base, 1)
        with self.assertRaises(ValueError):
            scan([1]*3+[2]*285, False, "down", self.base, 1)
        with self.assertRaises(ValueError):
            scan(self.tape, False, "up", self.base, 2)

    def test_crosscheck(self):
        instant = clock(prefixes(self.tape, False))
        original = dict(locked="0", potential="down", invited="1", missed="0", early="0")
        original.update({"mask_"+str(k): "1" for k in HORIZONS})
        checks = {(self.case, 1, mode): dict(original) for mode in ("bound", "hybrid")}
        audit_earlier(checks, self.case, 1, False, "down", instant)
        checks[self.case, 1, "hybrid"]["mask_60"] = "0"
        with self.assertRaises(ValueError):
            audit_earlier(checks, self.case, 1, False, "down", instant)
        audit_earlier(checks, replace(self.case, arm="adapt"), 1, False, "down", instant)
