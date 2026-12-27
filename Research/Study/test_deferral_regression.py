from dataclasses import replace
from fractions import Fraction as F
import unittest

from deferral import FEATURES, MODELS, Model
from deferral_archive import archive
from deferral_fit import pairs, statement
from deferral_regression import (DOMAINS, POSITIONS, QUANTA, Difference, choose, compare, difference,
                                 fit, solve, thresholds)


def vector(x):
    return (100, x, *((0,)*(len(FEATURES)-2)))


def eligible(domain, score, *, low=0, edits=-1, rescue=0, impending=True):
    return Difference(domain, True, impending, score, -100 if low > 0 else 100,
                      (F(0), F(low), F(0), F(0), F(0), F(0)), rescue, edits)


def skipped(domain):
    return Difference(domain, False, False, None, None, (F(0),)*6, 0, 0)


class Exact(unittest.TestCase):
    def test_gaussian_elimination(self):
        self.assertEqual(solve([[0, 2], [6, 4]], [3, 5]), (-F(1, 6), F(3, 2)))
        for x, y in (([], []), ([[1, 2]], [3]), ([[1, 1], [1, 1]], [3, 3])):
            with self.assertRaises(ValueError):
                solve(x, y)

    def test_intercept_and_ridge(self):
        constant = fit([(vector(0), 100)])
        self.assertEqual(constant.weights[0], F(1))
        self.assertEqual(constant.fixed[0], QUANTA)
        self.assertEqual(constant.scores, (100*QUANTA,))
        opposed = fit([(vector(100), 100), (vector(-100), -100)])
        self.assertEqual(opposed.weights[:2], (0, F(1, 3)))
        self.assertEqual(opposed.fixed[:2], (0, 333333))
        self.assertEqual(opposed.scores, (33333300, -33333300))
        self.assertEqual(round(F(-3, 2)), -2)
        self.assertEqual(round(F(5, 2)), 2)
        for data in ([], [(vector(0), 1)], [(vector(-101), 100)]):
            with self.assertRaises(ValueError):
                fit(data)

    def test_order_and_ties(self):
        self.assertEqual(thresholds([11, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1]), (10, 9, 8, 6, 3, 1))
        self.assertEqual(thresholds([-17, -17]), (-17,)*6)
        for x in ([], [1., 2.], [True]):
            with self.assertRaises(ValueError):
                thresholds(x)

    def test_unscored_examples_count_in_means(self):
        records = [case for domain in DOMAINS for case in (
            eligible(domain, 50, low=1), eligible(domain, 10, low=-1), skipped(domain))]
        options = compare(records, (50, 50, 10, 10, 10, 10))
        self.assertEqual(options[0].support, (3, 3))
        self.assertEqual(options[0].objective, (1, 0, 0, -F(1, 3), F(1, 3)))
        self.assertEqual(options[2].objective, (0, 0, 0, -F(2, 3), F(1, 3)))
        self.assertEqual(choose(options).p, 35)
        self.assertFalse(options[0].sufficient)
        self.assertTrue(options[2].sufficient)
        self.assertEqual(options[-2].objective, (0, 0, 0, 0, 0))
        self.assertEqual(options[-1].objective, options[2].objective)
        with self.assertRaises(ValueError):
            _ = options[-1].rank

    def test_ranking_and_support_do_not_relax(self):
        records = [eligible(d, 99) for d in DOMAINS]*2
        # A single worsening domain cannot be offset by improvements elsewhere.
        for domain in DOMAINS:
            records.append(eligible(domain, 30, low=2 if domain == DOMAINS[0] else -3))
        candidates = compare(records, (99, 99, 30, 30, 30, 30))
        self.assertEqual(choose(candidates).p, 10)
        self.assertEqual(candidates[2].objective[0], F(2))
        one_family = [replace(v, impending=False) if v.domain[0] == MODELS[0] else v for v in records]
        least = choose(compare(one_family, (99, 99, 30, 30, 30, 30)))
        self.assertEqual(least.p, 100)
        self.assertFalse(least.sufficient)
        with self.assertRaises(ValueError):
            choose(candidates[:-1])
        with self.assertRaises(ValueError):
            compare(records, (1, 2, 3))
        with self.assertRaises(ValueError):
            compare([records[0]], POSITIONS)

    def test_rescues_then_edits_precede_mean_saving(self):
        records = [eligible(d, 100) for d in DOMAINS]*2
        for d in DOMAINS:
            records.append(eligible(d, 90, rescue=1 if d == DOMAINS[-1] else 0))
        candidates = compare(records, (100, 100, 90, 90, 90, 90))
        self.assertEqual(choose(candidates).p, 10)
        self.assertEqual(candidates[2].objective[1], F(1, 3))
        records[-1] = replace(records[-1], rescues=0, edits=3)
        candidates = compare(records, (100, 100, 90, 90, 90, 90))
        self.assertEqual(choose(candidates).p, 10)
        self.assertEqual(candidates[2].objective[2], F(1, 3))

    def test_archived_pilots_are_pairs_not_observations(self):
        pilots, _ = archive("pilot")
        self.assertEqual(len(pilots), 144)
        for group in ("fit", "select", "pilot", "test"):
            with self.assertRaises(ValueError):
                pairs(pilots, group)
        rule = Model((0,)*15, 0)
        data = [difference(pair, rule) for pair in pilots]
        self.assertEqual(sum(v.eligible for v in data), sum(p.y is not None for p in pilots))
        self.assertEqual(sum(v.impending for v in data), sum(p.impending for p in pilots))
        self.assertTrue(all(not v.eligible or v.score == 0 for v in data))

    def test_only_integer_quantities_in_the_generated_score(self):
        example = statement(20, (1, -99999, 2)*5, -4400123, True).decode()
        self.assertIn("threshold: -4_400_123", example)
        self.assertEqual(example.count("-99_999"), 5)
        self.assertIn("supportedSelection = true", example)
        for prohibited in ("subject", "controller", "Double", "seed", "scenario"):
            self.assertNotIn(prohibited, example)


if __name__ == "__main__":
    unittest.main()
