from dataclasses import replace
import unittest

import numpy as np

from regime_table import GRID, FIELDS, family_weights, labels
from regime_network import (HIDDEN, PENALTY, Transform, cross_entropy, distribution,
                            forward, gradient, initialize, metrics)
from regime_portable import Portable, divide


class RegimeMethods(unittest.TestCase):
    def setUp(self):
        rng = np.random.default_rng(42)
        self.x = rng.integers(-30000, 30000, (48, len(FIELDS)), dtype=np.int64)
        self.y = rng.uniform(-.49, .49, size=len(self.x))
        self.w = family_weights(np.tile([1, 2, 901, 902, 903, 904], 8))
        self.t = Transform.from_samples(self.x, labels(self.y), self.w)
        self.params = initialize(self.t.prior, len(FIELDS), True)

    def test_labels(self):
        y = np.array([-.91, -.6, -.06, 0, .13, .57, .6, .9])
        target = labels(y)
        np.testing.assert_allclose(target.sum(axis=1), 1)
        np.testing.assert_allclose(target@GRID, np.clip(y, -.6, .6), atol=1e-14)
        np.testing.assert_allclose(labels([0]), np.eye(11)[[5]])
        np.testing.assert_allclose(target[2, 4:6], [.5, .5])
        self.assertRaises(ValueError, labels, [float("nan")])
        self.assertRaises(ValueError, labels, [[.2]])

    def test_weighting(self):
        by_group = self.w.reshape((8, 6))
        self.assertEqual(by_group[:, :2].sum(), by_group[:, 2:].sum())
        self.assertEqual(self.w.mean(), 1)
        self.assertRaises(ValueError, family_weights, np.array([1, 2]))
        np.testing.assert_allclose(np.average(self.t.apply(self.x), axis=0, weights=self.w), 0, atol=1e-12)
        constant = Transform.from_samples(np.ones_like(self.x), labels(self.y), self.w)
        np.testing.assert_allclose(constant.scale, .03)
        self.assertLessEqual(np.abs(constant.apply(self.x)).max(), 5)
        self.assertAlmostEqual(self.t.prior.sum(), 1)

    def test_gradient(self):
        x, y = self.t.apply(self.x), labels(self.y)
        for nonlinearity in (True, False):
            p = initialize(self.t.prior, len(FIELDS), nonlinearity)

            def cost():
                decay = .5*PENALTY*sum(np.sum(a*a) for a in p[::2])
                return np.mean(self.w*cross_entropy(distribution(forward(x, p)[1]), y)) + decay

            grads = gradient(x, y, self.w, p)
            for a, g in zip(p, grads, strict=True):
                for idx in (0, len(a.flat)//2+2, len(a.flat)-1):
                    old = a.flat[idx]
                    a.flat[idx] = old + 1e-5
                    plus = cost()
                    a.flat[idx] = old - 1e-5
                    minus = cost()
                    a.flat[idx] = old
                    self.assertAlmostEqual((plus-minus)/2e-5, g.flat[idx], places=7)

    def test_approximation(self):
        model = Portable.from_model(self.t, self.params)
        portable = Portable.from_data(model.as_dict())
        raw = forward(self.t.apply(self.x), self.params)[1]
        logits = portable.apply(self.x)/10000
        self.assertEqual(model.swift(), portable.swift())
        self.assertTrue(np.all(np.abs(raw-logits) < .001))
        a = metrics(distribution(raw), self.y, self.w)
        b = metrics(distribution(logits), self.y, self.w)
        self.assertLess(abs(a["cross_entropy"]-b["cross_entropy"]), .001)
        np.testing.assert_array_equal(divide(np.array([-16,-15,-14,14,15,16]), 10), [-2,-2,-1,1,2,2])
        self.assertEqual(model.w1.shape, (25, HIDDEN))

    def test_invalid_integer_models(self):
        model = Portable.from_model(self.t, self.params)
        self.assertRaises(ValueError, replace, model, gain=np.array([1]*24))
        self.assertRaises(ValueError, replace, model, logPrior=np.ones_like(model.logPrior))
        self.assertRaises(ValueError, replace, model, table=np.ones_like(model.table))
        self.assertRaises(ValueError, replace, model, b1=np.full(HIDDEN, np.iinfo(np.int64).min))
        self.assertRaises(ValueError, model.apply, -1000*self.x)
        self.assertRaises(ValueError, model.apply, self.x.astype(np.float64))
        self.assertRaises(ValueError, model.apply, self.x[:, :-1])
