"""Synthetic counterexamples for TA-15. No original cohort is needed for these tests."""
import unittest

from joint_cases import (DAYS, NAMES, PLASMA, POLICIES, RESCUES, ZONES, Result, average,
                         measure, signal)
from metrics import Case


def result(x=0, y=1, **d):
    if set(d) - set(NAMES):
        raise KeyError(d)
    return Result(1, x, y, 0, 0, tuple(d.get(k, 0) for k in NAMES))


def fixture():
    blank = dict(stimuli="same", edits=0, coverage=100, plasma_coverage=100, hit24=1, rescues=0,
                 tir=100, tbr70=0, tbr54=0, plasma_tir=100, plasma_tbr70=0, plasma_tbr54=0)
    for i in range(1, 7):
        blank.update({f"d{i}_{k}": blank[k] for k in ("tir", "tbr70", "tbr54")})
    data = {Case(arm, 1, 7, "up", policy): dict(blank) for arm in ("a", "b") for policy in POLICIES}
    data[Case("b", 1, 7, "up", "standard")]["edits"] = 1
    return data


class JointCases(unittest.TestCase):
    def test_favorable_means_can_hide_zero_successful_cases(self):
        a = result(fixed_tir=-5)
        b = result(1, 1, fixed_tir=10)
        self.assertFalse(a.goal)
        self.assertFalse(b.goal)
        self.assertTrue(average([a, b]).goal)
        self.assertEqual(average([a, b]).report()["fixed_tir"], 5)
        self.assertEqual(average([a, b]).count, 2)
        self.assertRaises(ValueError, average, [])

    def test_no_saving_from_zero_and_symmetric_converse(self):
        self.assertEqual(result(0, 0).kind, "both_zero")
        self.assertEqual(result(2, 2).kind, "same_positive")
        self.assertEqual(result(1, 0).kind, "more")
        self.assertTrue(result(1, 0).reverse)
        self.assertFalse(result(1, 0, standard_tbr54=-5).reverse)
        self.assertFalse(result(0, 0, fixed_tir=80).goal)
        self.assertRaises(ValueError, result, -1, 0)

    def test_every_bound_matters_in_its_own_tier(self):
        neutral = result()
        self.assertEqual(len(NAMES), 50)
        self.assertTrue(neutral.goal and neutral.guarded and neutral.daily)
        for k in NAMES:
            with self.subTest(k=k):
                loss = result(**{k: -5 if k.endswith("_tir") else 1 if k in RESCUES else 5})
                self.assertEqual(loss.goal, k not in ZONES)
                self.assertEqual(loss.guarded, k in DAYS)
                self.assertFalse(loss.daily)
                self.assertEqual(loss.kind, "fewer_missed" if k in ZONES else "fewer_met")
                if k in PLASMA:
                    self.assertTrue(loss.cgm)

    def test_return_without_hit_does_not_count(self):
        row = dict(hit24=0, return_h=6, false_shift=1)
        self.assertFalse(signal(row, "pulseUp"))
        row["hit24"] = 1
        self.assertTrue(signal(row, "pulseUp"))
        row["return_h"] = None
        self.assertFalse(signal(row, "pulseUp"))
        row["return_h"] = 24
        self.assertTrue(signal(row, "pulseDown"))
        row["return_h"] = 24 + 1/12
        self.assertFalse(signal(row, "pulseDown"))
        self.assertTrue(signal(row, "down"))
        self.assertFalse(signal(row, "stable"))
        row["false_shift"] = 0
        self.assertTrue(signal(row, "stable"))
        self.assertRaises(ValueError, signal, row, "gap")

    def test_five_minute_loss_and_consistent_days(self):
        data = fixture()
        details = data[Case("a", 1, 7, "up", "standard")]
        self.assertTrue(measure(data, "a", "b", 1, 7, "up").result.goal)
        details.update(tir=100*1727/1728, tbr70=100/1728)
        self.assertRaises(ValueError, measure, data, "a", "b", 1, 7, "up")
        details.update(d5_tir=100*287/288, d5_tbr70=100/288)
        report = measure(data, "a", "b", 1, 7, "up").result.report(daily=True)
        self.assertEqual((report["standard_tir"], report["standard_tbr70"]), (-5, 5))
        self.assertEqual(report["category"], "fewer_missed")
        self.assertEqual(report["standard_d5_tbr70"], 5)

    def test_reject_incomplete_or_unmatched_worlds(self):
        for key, value in (("coverage", 99), ("plasma_coverage", 0), ("edits", 1), ("stimuli", "other")):
            data = fixture()
            data[Case("a", 1, 7, "up", "fixed")][key] = value
            self.assertRaises(ValueError, measure, data, "a", "b", 1, 7, "up")
        self.assertRaises(ValueError, measure, fixture(), "a", "a", 1, 7, "up")


if __name__ == "__main__":
    unittest.main()
