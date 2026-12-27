"""Properties of shared-control TA-25b bounds, independent of the study outcomes."""
from itertools import product
import unittest

from metrics import SCENARIOS
from review_bounds import GRID, STANDARD
from stable_bounds import (QUESTIONS, Interval, combined, contrast, group_contrasts, paired,
                           summary, total)


def trial(member, scenario, delta, rule=STANDARD):
    return dict(subject=member[0], seed=member[1], scenario=scenario, group="test", arm="a", reference="b",
                rule=rule.key, shifts=rule.shifts, lower=delta, upper=delta,
                left_lower=max(0, delta), left_upper=max(0, delta), left_complete=1,
                right_lower=max(0, -delta), right_upper=max(0, -delta), right_complete=1)


class TestIntervals(unittest.TestCase):
    def test_exact_on_all_small_boxes_with_one_common_control(self):
        intervals = [Interval(a, b) for a in range(-2, 3) for b in range(a, 3)]
        n = 0
        for items in product(intervals, repeat=3):
            values = []
            for u, d, k in product(*(range(v.lo, v.hi+1) for v in items)):
                values.append((max(u, d), max(u-k, d-k), max(u, d, u-k, d-k)))
                n += 1
            computed = combined(*items)
            for label, series in zip(QUESTIONS, zip(*values, strict=True), strict=True):
                self.assertEqual(computed[label], Interval(min(series), max(series)))
        self.assertEqual(n, 42875)

    def test_empty_reversed_and_inexact(self):
        self.assertRaises(ValueError, total, [])
        for bad in ((0, -1), (False, 1), (-1, 0.1)):
            self.assertRaises(ValueError, Interval, *bad)

    def test_stable_penalty_alone_cannot_win(self):
        outcome = combined(Interval(-1, 0), Interval(0, 0), Interval(2, 2))
        self.assertLess(outcome["extra"].hi, 0)
        self.assertEqual(outcome["joint"], Interval(0, 0))

    def test_favorable_direct_can_be_unresolved(self):
        outcome = combined(Interval(-3, -2), Interval(-2, -1), Interval(-2, 0))
        self.assertEqual(outcome["joint"], Interval(-2, 1))
        self.assertEqual(outcome["direct"], Interval(-2, -1))

    def test_totals_before_maximum(self):
        a, b = (1, 1), (2, 1)
        worlds = {key: {a: Interval(0, 0), b: Interval(0, 0)} for key in SCENARIOS}
        worlds["up"][a] = worlds["down"][b] = Interval(-1, -1)
        self.assertEqual(contrast(worlds, [a, b], {})[0]["joint_upper"], -1)
        for m in (a, b):
            self.assertEqual(contrast(worlds, [m], {})[0]["joint_result"], "excluded")


class TestCompleteness(unittest.TestCase):
    def setUp(self):
        self.m = [(1, 3), (2, 3)]
        self.rows = [trial(m, event, -1 if event != "stable" else 0, rule)
                     for rule, event, m in product(GRID, SCENARIOS, self.m)]
        self.args = (self.m, "test", "a", "b")

    def test_grid(self):
        groups, profiles = group_contrasts(self.rows, *self.args)
        self.assertEqual((len(groups), len(profiles)), (162, 324))
        results = summary(groups)
        self.assertEqual(len(results), 18)
        self.assertEqual({r["rules"] for r in results}, {81, 8, 1})
        self.assertTrue(all(r["guaranteed"] == r["rules"] for r in results))
        self.assertRaises(ValueError, summary, groups[1:])
        self.assertRaises(ValueError, summary, profiles)

    def test_bad_keys_and_counts(self):
        self.assertRaises(ValueError, group_contrasts, self.rows[:-1], *self.args)
        for change in (dict(arm="c"), dict(reference="c"), dict(subject=88), dict(rule="bad"), dict(shifts=1),
                       dict(scenario="elsewhere"), dict(lower=-2), dict(subject=2), dict(left_upper=4),
                       dict(left_complete=0, rule=STANDARD.key)):
            changed = list(self.rows)
            idx = next(i for i, t in enumerate(changed) if t["rule"] == STANDARD.key)
            changed[idx] = dict(changed[idx], **change)
            with self.subTest(change=change):
                self.assertRaises(ValueError, group_contrasts, changed, *self.args)

    def test_incomplete_pairs(self):
        m = self.m[0]
        rows = {e: {m: trial(m, e, 0)} for e in SCENARIOS}
        self.assertRaises(ValueError, paired, STANDARD, [m, m], rows)
        self.assertRaises(ValueError, paired, STANDARD, self.m, rows)
        rows.pop("stable")
        self.assertRaises(ValueError, paired, STANDARD, [m], rows)


if __name__ == "__main__":
    unittest.main()
