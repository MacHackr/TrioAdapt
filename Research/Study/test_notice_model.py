from dataclasses import replace
from unittest import TestCase

from notice import Example, WIDTH, features
from notice_model import bound, calibrate, invite, late_signal, prospective, threshold


class NoticeModelTests(TestCase):
    def setUp(self):
        self.row = dict(weights=[1]*WIDTH, intercept=0, threshold=7)
        self.example = Example(1, 9090, "down", "combined", 3, False, False, "down", (9,) + (0,)*(WIDTH-1))

    def test_correct_one_based_ranks_and_ties(self):
        for size in (0, 1, 18, 19, 20, 38, 39, 59, 99):
            values = {i: size-i for i in range(size)}
            expected = (size + 1) // 20
            result = threshold(values)
            self.assertEqual(result["threshold"], expected or None)
            self.assertEqual(result["below"], max(0, expected-1))
        self.assertEqual(threshold(dict.fromkeys(range(99), 7))["below"], 0)

    def test_all_days_and_both_arms_of_one_world_count_only_once(self):
        a = self.example
        b = replace(a, day=5, controller="memory", vector=(3,) + a.vector[1:])
        c = replace(b, day=1, controller="combined", event="up")
        chosen, details, groups = calibrate([a, b, c], self.row, "down")
        self.assertEqual(details["sim"]["n"], 1)
        self.assertEqual((groups[0]["events"], groups[0]["minimum"]), (2, 3))
        self.assertIsNone(chosen)
        rows = [replace(a, scenario=str(i), subject=subject, vector=(i+offset,) + a.vector[1:])
                for subject, offset in ((1, 7), (901, -9)) for i in range(39)]
        self.assertEqual(calibrate(rows, self.row, "down")[0], -8)
        self.assertRaises(ValueError, calibrate, [replace(a, seed=9070)], self.row, "up")

    def test_guardrails_and_separation_of_time_windows(self):
        self.assertLess(bound(self.row), 2**63)
        self.assertRaises(OverflowError, bound, {**self.row, "weights": [2**62] * WIDTH})
        self.assertRaises(ValueError, bound, {**self.row, "weights": [0]})
        model = {kind: {**self.row, "threshold": 10**8} for kind in ("up", "down")}
        self.assertFalse(prospective(model, [100]*216, False)[1])
        self.assertTrue(prospective(model, [None]*216, False)[1])
        self.assertFalse(prospective(model, [None]*216, True)[1])
        self.assertRaises(ValueError, prospective, model, [100]*217, False)
        model["down"]["threshold"] = sum(features([100]*216))
        self.assertTrue(prospective(model, [100]*216, False)[1])
        model["down"]["threshold"] = None
        self.assertTrue(invite(model, self.example.vector, False, False)[1])
        self.assertTrue(late_signal([69] + [120]*71))
        self.assertFalse(late_signal([70] + [120]*71))
        self.assertTrue(late_signal([None]*8 + [120]*64))
        self.assertFalse(late_signal([None]*7 + [120]*65))
        self.assertRaises(ValueError, late_signal, [100]*216)
