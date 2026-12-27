import unittest

import numpy as np

from regime_filter import (BIASES, CELLS, SHIFTS, SWITCH, design, discretize, likelihood, marginal,
                           run, summarize, transition)
from regime_select import measure, order


class SyntheticFilter(unittest.TestCase):
    def setUp(self):
        self.p = design()[40]
        self.count = np.full((4, 24), 12, dtype=np.int64)
        self.logits = np.zeros((*self.count.shape, 11), dtype=np.int64)
        self.prior = np.zeros(11, dtype=np.int64)

    def test_transitions(self):
        self.assertEqual(len(set(design())), 120)
        self.assertEqual(CELLS, 65)
        for p in (design()[0], design()[-1]):
            start, new = p.initial()
            self.assertAlmostEqual(start.sum(), 1)
            np.testing.assert_allclose(new[1:7], new[7:])
            self.assertAlmostEqual(start[:, 0].sum(), .96)
            unit = np.eye(CELLS).reshape(CELLS, 5, 13)
            advanced = transition(unit, p, new)
            np.testing.assert_allclose(advanced.sum(axis=2), unit.sum(axis=2), atol=1e-14)
            np.testing.assert_allclose(advanced[0, 0, 1:], new[1:]/p.onset)
            self.assertAlmostEqual(advanced[1, 0, 0], 1/p.brief)
            self.assertAlmostEqual(advanced[7, 0, 0], 1/p.sustained)
            self.assertAlmostEqual(advanced[1, 0, 12], SWITCH*new[12])

    def test_observations(self):
        # Shape of a linear ramp. Both duration classes see exactly the same log evidence.
        slope = (np.arange(11)-5)*1000
        values = self.logits + slope
        x = likelihood(self.count, values, self.prior)
        np.testing.assert_allclose(x[..., 1:7], x[..., 7:])
        self.assertAlmostEqual(x[0, 0, 2, 0], -.5)
        self.assertAlmostEqual(x[0, 0, 3, 0], -.5 + .09/.12*.1)
        shifted = likelihood(self.count, values, self.prior, np.full_like(self.count, .12, dtype=float))
        self.assertAlmostEqual(shifted[0, 0, 2, 0], -.6)
        clipped = likelihood(self.count, values*100, self.prior, np.full(self.count.shape, 1.))
        self.assertEqual(clipped.min(), -6.)
        self.count[2, 3] = 7
        missing = likelihood(self.count, values, self.prior)
        self.assertEqual(missing[3, 2].sum(), 0.)
        np.testing.assert_allclose(likelihood(self.count, self.logits+slope, slope), 0.)

    def test_sequence_and_missing(self):
        self.logits[:, :, 8] = 40000
        before = likelihood(self.count, self.logits, self.prior)
        joint = run(self.p, self.count, before)
        self.assertTrue(np.all(summarize(joint)["change"][:, -1] > .05))
        self.logits[:, 16:] = -self.logits[:, 16:]
        changed = run(self.p, self.count, likelihood(self.count, self.logits, self.prior))
        np.testing.assert_array_equal(joint[:, :16], changed[:, :16])
        self.count[:, 13:19] = 0
        reset = run(self.p, self.count, likelihood(self.count, self.logits, self.prior))
        np.testing.assert_allclose(reset[0, 18], self.p.initial()[0])
        self.assertGreater(np.max(np.abs(reset[0, 17]-self.p.initial()[0])), 1e-4)
        np.testing.assert_allclose(reset[0, 19], run(self.p, self.count[:, 19:], likelihood(
            self.count[:, 19:], self.logits[:, 19:], self.prior))[0, 0])

    def test_ablations(self):
        self.logits[:, :, 7] = 30000
        ratios = likelihood(self.count, self.logits, self.prior)
        long = run(self.p, self.count, ratios, "long")
        zero = run(self.p, self.count, ratios, "zero")
        self.assertEqual(long[..., 1:7].sum(), 0.)
        self.assertEqual(zero[..., BIASES != 0, :].sum(), 0.)
        for state in (long, zero):
            np.testing.assert_allclose(marginal(state).sum(axis=-1), 1., atol=1e-13)
        self.assertRaises(ValueError, self.p.initial, "random")

    def test_grid_and_scoring(self):
        x = np.array([-.57, -.31, .035, .29, .41])
        mass = discretize(x)
        np.testing.assert_allclose(mass@SHIFTS, np.clip(x, -.36, .36), atol=1e-14)
        true = np.zeros(self.count.shape)
        weight = np.ones((*self.count.T.shape, 5, 13))
        row = measure(self.p, self.count, weight, true, discretize(true), np.array([True, True, False, False]))
        self.assertAlmostEqual(row["sim_rps"], row["hov_rps"])
        self.assertAlmostEqual(row["mae"], 0.)
        self.assertEqual(order(row), (row["worst"], row["mean"], row["mae"], row["index"]))
