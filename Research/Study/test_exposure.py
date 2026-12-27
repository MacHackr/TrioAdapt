"""Cross-check the retrospective flags and the exact, predeclared comparison list."""
from dataclasses import replace
from pathlib import Path
import tempfile
import unittest

import exposure as ex


def readings(low, n, longest, deep=0, m=0, edits=0, rescues=0, target=1200, plasma=20):
    def share(value):
        return 100 * value / ex.INTERVALS
    return dict(coverage=100, tir=share(target), tbr70=share(low), tbr54=share(deep),
                plasma_tbr70=share(plasma), episodes70=n, episodes54=m,
                longest_low_min=longest, edits=edits, rescues=rescues, stimuli="a" * 64)


class ExposureTests(unittest.TestCase):
    def test_overlap_means_one_history(self):
        # Shorter total but longer maximum, more episodes at both cutoffs,
        # more simulated rescues and more plasma exposure.
        a = readings(12, 2, 45, 6, 2, edits=0, rescues=2, plasma=22)
        b = readings(14, 1, 40, 7, 1, edits=1, rescues=1)
        fields, flags = ex.compare(a, b)
        self.assertEqual((fields["low70_min_delta"], fields["longest_low_min_delta"]), (-10, 5))
        self.assertEqual(flags, dict(lower70_more_runs=1, lower70_longer=1, lower70_more_rescues=1,
                                     lower70_any=1, equal70_any=0, lower54_more_runs=1, saved_and_zones=1,
                                     saved_and_zones_other_rise=1, lower70_more_plasma=1))
        self.assertFalse(any(ex.compare(b, a)[1].values()))

    def test_short_runs_and_equal_duration(self):
        a = readings(2, 0, 10)
        b = readings(2, 0, 5, edits=1)
        flags = ex.compare(a, b)[1]
        self.assertEqual(flags["equal70_any"], 1)
        self.assertEqual(flags["lower70_any"], 0)
        self.assertEqual(flags["saved_and_zones_other_rise"], 1)
        self.assertEqual(ex.compare(a, dict(b, tir=b["tir"] + 100 / ex.INTERVALS))[1]["saved_and_zones"], 0)
        self.assertFalse(any(ex.compare(a, a)[1].values()))

    def test_deep_runs_need_not_be_fewer(self):
        result = ex.metrics(readings(8, 1, 40, 6, 2))
        self.assertEqual((result["episodes70"], result["episodes54"]), (1, 2))
        self.assertEqual(ex.metrics(readings(0, 0, 0))["longest_low_min"], 0)

    def test_reject_contradictions(self):
        a = readings(8, 1, 40)
        for b in (dict(a, stimuli="b"*64), readings(2, 1, 10), readings(3, 0, 15),
                  readings(4, 2, 15), readings(7, 2, 30), readings(0, 0, 10),
                  readings(9, 0, 10, 6, 1), readings(6, 1, 12)):
            with self.assertRaises(ValueError):
                ex.compare(a, b)
        with self.assertRaises(ValueError):
            ex.compare(readings(0, 0, 0, target=0), dict(readings(0, 0, 0, target=0), coverage=50))

    def test_complete_plan_and_predictors(self):
        total = 0
        for plan, ref in ex.CONTRASTS:
            path, left = ex.source(plan)
            table = ex.load(ex.RESULTS / path, left)
            _, right = ex.matrix(plan, ref)
            arm = ex.ARMS[plan]
            for case in right:
                ex.metrics(table[replace(case, arm=arm)])
            total += len(right)
        self.assertEqual((len(ex.CONTRASTS), total), (11, 1816))
        with self.assertRaises(ValueError):
            ex.build("validation", "sigmoid")

    def test_full_roundtrip_and_tamper(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for path, _ in (ex.source("validation"), ex.matrix("validation", "trio")):
                (root / path).parent.mkdir(exist_ok=True)
                (root / path).write_bytes((ex.RESULTS / path).read_bytes())
            self.assertEqual(ex.run("validation", "trio", True, root), 80)
            self.assertEqual(ex.run("validation", "trio", False, root), 80)
            table = root / "Exposure/validation-trio-groups.csv"
            table.write_bytes(table.read_bytes() + b"x")
            for write in (False, True):
                with self.assertRaises(ValueError):
                    ex.run("validation", "trio", write, root)
            original = root / ex.matrix("validation", "trio")[0]
            original.with_suffix(".partial.csv").write_bytes(original.read_bytes())
            with self.assertRaises(ValueError):
                ex.build("validation", "trio", root)


if __name__ == "__main__":
    unittest.main()
