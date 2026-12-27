"""TA-23. Pairing, shared thresholds, summed bounds and separate starting profiles."""
from dataclasses import replace
from itertools import product
import unittest

from metrics import Case, SCENARIOS
from review_bounds import Day, GRID, Interval, STANDARD, trace
from review_sensitivity import aggregate, bounds, endpoints, evaluate, joint


def history(values):
    return trace(values, STANDARD), trace(values, STANDARD, 0)


def rows(seed, group, subject=3):
    left = history((Day(0, 0, 72),)*6)
    right = history((Day(0, 0, 73),)*6)
    return [(group, Case("trio", subject, seed, s, "fixed"), left, right) for s in SCENARIOS]


class ReviewSensitivityTests(unittest.TestCase):
    def test_summed_guarantees_and_sources(self):
        data = evaluate("primary", "trio", rows(4101, "primary") + rows(4102, "primary"))
        self.assertEqual(len(data["cases"]), 810)
        self.assertEqual(len(data["groups"]), 405)
        self.assertEqual(len(data["joint"]), 81)
        self.assertEqual([r["rule"] for r in data["joint"]], [rule.key for rule in GRID])
        for r in data["joint"]:
            high = int(r["rule"].split("_")[2])
            expected = {72: "undetermined", 73: "guaranteed", 74: "excluded"}[high]
            self.assertEqual(r["result"], expected)
            self.assertEqual(r["up_lower"], {72: -4, 73: -6, 74: 0}[high])
            self.assertEqual(r["down_upper"], 0 if high != 73 else -6)
        for group in data["groups"]:
            self.assertEqual(group["both_complete"], 0 if group["rule"].split("_")[2] == "72" else 2)

    def test_starts_do_not_cancel_each_other(self):
        a = rows(9301, "offset-low", 401)
        b = [(g, c, right, left) for g, c, left, right in rows(9302, "offset-high", 401)]
        data = evaluate("offset", "trio", a + b)
        self.assertEqual(len(data["joint"]), 162)
        self.assertEqual([r["result"] for r in data["joint"] if not r["shifts"]], ["guaranteed", "excluded"])

    def test_difference_encloses_all_continuations(self):
        for low, high, a, b in product(range(4), repeat=4):
            if low <= high and a <= b:
                left = Interval((), "", low, high, 0)
                right = replace(left, lower=a, upper=b)
                result = bounds(left, right)
                ds = [x - y for x in range(low, high+1) for y in range(a, b+1)]
                self.assertEqual((result["lower"], result["upper"]), (min(ds), max(ds)))

    def test_malformed_comparisons(self):
        with self.assertRaisesRegex(ValueError, "Unplanned"):
            endpoints("coordination", "logarithmic")
        with self.assertRaisesRegex(ValueError, "Unexpected group"):
            evaluate("offset", "trio", rows(9301, "offset-low", 401))
        with self.assertRaisesRegex(ValueError, "Missing"):
            joint({}, {})
        with self.assertRaisesRegex(ValueError, "repeated"):
            aggregate({}, "up", [dict(subject=3, seed=4101)]*2)


if __name__ == "__main__":
    unittest.main()
