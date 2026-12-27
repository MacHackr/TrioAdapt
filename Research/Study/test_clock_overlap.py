from itertools import product
import unittest

from clock_overlap import compare, matrix, summarize, validate_split, slices, zones
from metrics import DAY, exposure


class ClockOverlapTests(unittest.TestCase):
    def test_cells_and_direction(self):
        for i, j in product(range(4), repeat=2):
            row = compare([i], [j], allow_missing=False)
            self.assertEqual(row[f"m{i}{j}_min"], 5)
            self.assertEqual(row["target_net_min"], 5*((j == 2) - (i == 2)))
            self.assertEqual(row["low54_net_min"], 5*((j == 0) - (i == 0)))
            self.assertEqual(row["low70_net_min"], 5*((j <= 1) - (i <= 1)))
            self.assertEqual(row["low70_both_min"], 5*int(i <= 1 and j <= 1))

    def test_zero_net_with_no_shared_minutes(self):
        row = compare([0, 2, 1, 3], [2, 0, 3, 1], allow_missing=False)
        for k, count in (("low70", 10), ("low54", 5), ("target", 5)):
            self.assertEqual(row[k+"_net_min"], 0)
            self.assertEqual(row[k+"_both_min"], 0)
            self.assertEqual(row[k+"_bidirectional"], 1)
            self.assertEqual(row[k+"_trio_only_min"], count)
            self.assertEqual(row[k+"_learner_only_min"], count)

    def test_unequal_gaps_and_invalid_inputs(self):
        for a, b in (([], []), ([None], [None]), ([None, 1], [1, None]), ([0], [1, 2]),
                     ([True], [2]), ([0], [-1]), ([4], [2]), ([0], [0.0])):
            with self.assertRaises(ValueError):
                matrix(a, b, allow_missing=True)
        a = [None, 1]
        with self.assertRaises(ValueError):
            matrix(a, a, allow_missing=False)
        row = compare(a, a, allow_missing=True)
        self.assertEqual((row["observed_min"], row["missing_min"], row["low70_both_min"]), (5, 5, 5))
        with self.assertRaises(ValueError):
            validate_split(row, "target", [2, 1], [1, 1])

    def test_thresholds(self):
        cgm = [53, 54, 69, 70, 180, 181, 250, None] * (DAY * 6 // 8)
        self.assertEqual(zones(dict(cgm=cgm), "sensor")[:8], [0, 1, 1, 2, 2, 3, 3, None])
        with self.assertRaises(ValueError):
            zones(dict(cgm=cgm[:-1]), "sensor")
        with self.assertRaises(ValueError):
            zones(dict(cgm=cgm), "plasma")

    @staticmethod
    def totals(cgm):
        result = exposure(cgm)
        for i in range(6):
            result.update({f"d{i+1}_{k}": v for k, v in exposure(cgm[i*DAY:(i+1)*DAY]).items()})
        return result

    def test_separate_direction_on_different_days(self):
        a = [53]*DAY + [100]*DAY*5
        b = [100]*DAY + [53]*DAY + [100]*DAY*4
        totals = self.totals(a), self.totals(b)
        details = slices(dict(cgm=a), dict(cgm=b), "sensor", *totals)
        self.assertEqual([r["low70_bidirectional"] for r in details], [1, 0, 0, 0, 0, 0, 0])
        self.assertEqual([r["target_net_min"] for r in details], [0, 1440, -1440, 0, 0, 0, 0])
        with self.assertRaises(ValueError):
            slices(dict(cgm=a), dict(cgm=b), "sensor", *reversed(totals))
        group = dict(plan="demo", arm="adapt", scenario="up", policy="fixed", offset=0, signal="sensor")
        rows = [dict(group, subject=s, seed=k, **r) for s, k in ((3, 1), (3, 2), (4, 1)) for r in details]
        summary = summarize(rows)
        self.assertEqual(len(summary), 7)
        self.assertEqual(summary[0]["profiles"], 2)
        self.assertEqual(summary[0]["pairs"], 3)
        self.assertEqual(summary[0]["low70_bidirectional"], 3)
        self.assertEqual(summary[2]["target_net_min"], -4320)
        with self.assertRaises(ValueError):
            summarize(rows + [rows[-1]])

    def test_model_calendar_and_previous_totals(self):
        a = dict(changes=[[0, 2], [DAY, 3]])
        b = dict(changes=[[0, 2], [DAY, 1]])
        left = dict(plasma_tbr70=0, plasma_tbr54=0, plasma_tir=100/6)
        right = dict(left, plasma_tbr70=500/6)
        result = slices(a, b, "model", left, right)
        self.assertEqual(result[0]["low70_learner_only_min"], 7200)
        self.assertEqual(result[1]["target_both_min"], 1440)
        with self.assertRaises(ValueError):
            slices(a, b, "model", left, dict(right, plasma_tbr70=0))


if __name__ == "__main__":
    unittest.main()
