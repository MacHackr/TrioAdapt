from collections import Counter
from fractions import Fraction
from itertools import product
import unittest

import numpy as np

from profile_space import (DRAWS, ENDPOINTS, RULES, Sample, approximate, bounds, condition,
                           distribution, exhaustive, passes, verdict)


class JointSpace(unittest.TestCase):
    def test_exact_weights(self):
        for size in range(1, 6):
            direct = Counter(tuple(x.count(j) for j in range(size)) for x in product(range(size), repeat=size))
            s = exhaustive(size)
            self.assertEqual(direct, dict(zip(map(tuple, s.weights), s.frequency, strict=True)))
        full = exhaustive(8)
        self.assertEqual(full.draws, 16777216)
        self.assertEqual(len(full.weights), 6435)
        self.assertEqual(int(full.frequency.max()), 40320)
        self.assertTrue(np.all(full.weights.T @ full.frequency == full.draws))

    def test_interpolated_percentiles(self):
        sample = exhaustive(4)
        matrix = np.arange(4*14).reshape((4, 14)) - 28
        matrix[1, 5] = 100
        totals = sample.sums(matrix)
        direct = np.array([matrix[list(x)].sum(axis=0) for x in product(range(4), repeat=4)])
        for k in range(14):
            expected = np.quantile(direct[:, k], (.025, .975), method="linear")
            found = bounds(totals[:, k], sample.frequency)
            self.assertTrue(np.allclose(expected, [float(v) for v in found], rtol=0, atol=1e-12))
        self.assertEqual(bounds([-1, 1], [1, 1]), (Fraction(-19, 20), Fraction(19, 20)))
        self.assertEqual(bounds([-1], [1]), (Fraction(-1), Fraction(-1)))
        self.assertEqual(bounds([-7, 0, 7], [1, 39, 1]), (Fraction(0), Fraction(0)))

    def test_common_weights_preserve_tradeoffs(self):
        matrix = np.zeros((2, 14), dtype=np.int64)
        matrix[0, 6] = -1
        matrix[1, 13] = -1
        s = exhaustive(2)
        r = distribution(s.sums(matrix), s.frequency)
        self.assertEqual((r["draws"], r["up7"], r["down7"], r["glucose12"], r["edits2"], r["all14"]),
                         (4, 3, 3, 4, 2, 2))
        self.assertEqual((r["met12"], r["met13"], r["met14"]), (0, 2, 2))
        matrix[0, 10] = -1
        r = distribution(s.sums(matrix), s.frequency)
        self.assertEqual(r["all14"], 0)

    def test_boundary_signs(self):
        self.assertEqual(len(ENDPOINTS), 14)
        self.assertEqual([i for i, t in enumerate(ENDPOINTS) if t[-1] == "edits"], [6, 13])
        self.assertEqual(int(passes(np.zeros((1, 14), dtype=int)).sum()), 12)
        for rule in RULES:
            self.assertEqual(condition(rule, 0), rule != "< 0")
            self.assertEqual(verdict(rule, -1, 1), "uncertain")
        self.assertEqual(verdict("< 0", -1, 0), "uncertain")
        self.assertEqual(verdict("< 0", 0, 0), "contradicts")
        self.assertEqual(verdict(">= 0", 0, 0), "meets")
        with self.assertRaises(ValueError):
            verdict("< 0", 0, -1)

    def test_resampling_and_rejections(self):
        matrix = np.arange(8*14).reshape(8, 14)
        sample = approximate(8)
        draws = np.random.default_rng(20261226).integers(0, 8, size=(10000, 8))
        self.assertEqual(sample.draws, DRAWS)
        self.assertTrue(np.array_equal(sample.sums(matrix), matrix[draws].sum(axis=1)))
        with self.assertRaises(ValueError):
            Sample([[1, 2]], [1])
        with self.assertRaises(ValueError):
            Sample([[1, 1]], [0])
        with self.assertRaises(ValueError):
            distribution(matrix[:-1], [1]*8)
        with self.assertRaises(ValueError):
            exhaustive(9)
        with self.assertRaises(ValueError):
            passes(matrix.astype(float))
