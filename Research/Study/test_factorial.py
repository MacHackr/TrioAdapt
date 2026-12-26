from dataclasses import replace
from fractions import Fraction
from unittest import TestCase

from analyze import dataset
from factorial import MEASURES, contrasts, report, value
from inference import estimate, exact, grouped


class FactorialTests(TestCase):
    def test_exact_main_effects_and_interaction(self):
        def diffs(*x):
            return {k: a-b for k, (a, b) in contrasts(*x).items()}
        self.assertEqual(diffs(3, 5, 6, 8), {"return": 2, "forecast": 3, "interaction": 0, "total": 5})
        self.assertEqual(diffs(0, 0, 0, 1),
                         {"return": Fraction(1, 2), "forecast": Fraction(1, 2), "interaction": 1, "total": 1})
        values = diffs(Fraction(3, 17), Fraction(2, 29), Fraction(-4, 21), Fraction(2, 13))
        self.assertEqual(values["return"] + values["forecast"], Fraction(2, 13)-Fraction(3, 17))

    def test_every_censored_case_counts(self):
        rec = {"response_h": None, "return_h": None}
        self.assertEqual(value(rec, "restricted_response_h", "up"), 144)
        self.assertEqual(value(rec, "restricted_response_h", "reverse"), 72)
        self.assertEqual(value(rec, "restricted_response_h", "briefUp"), 6)
        self.assertEqual(value(rec, "restricted_return_all_h", "pulseDown"), 120)
        self.assertEqual(value({"return_h": 73/12}, "restricted_return_all_h", "pulseUp"), Fraction(73, 12))
        self.assertRaises(ValueError, value, rec, "restricted_response_h", "stable")
        self.assertRaises(ValueError, value, rec, "restricted_return_all_h", "up")

    def test_all_totals_match_independent_paired_estimator(self):
        plan = "validation"
        rows = dataset(plan, "combined")
        summary = report(plan, rows)
        self.assertEqual(len(summary), (10 * len(MEASURES) + 6) * 4)
        groups = grouped(plan, rows, "combined", "adapt")
        for record in summary:
            metric = record["metric"]
            if record["contrast"] != "total" or metric not in MEASURES:
                continue
            pairs = groups[(record["scenario"], record["policy"], record["option"])]
            check = estimate(pairs, [exact(p.left, metric) for p in pairs], [exact(p.right, metric) for p in pairs])
            self.assertEqual({key: record[key] for key in check}, check)
        case = replace(next(iter(rows)), arm="calibrated")
        rows[case]["stimuli"] = "0"*64
        self.assertRaisesRegex(ValueError, "Unpaired", report, plan, rows)
