from itertools import product
from math import exp, fsum, log
from random import Random
from unittest import TestCase

from metrics import LENGTH
from pool_math import Audit, FLAT, INITIAL, N, RATES, label, mixture, schedule


class Mixture(TestCase):
    def test_explicit_paths(self):
        # No forward recurrence: every one of the 4*5^4 full paths is assigned its own prior.
        data = [([0., .1, .2, .4, .9], 1., 1.), ([.1, .4, .3, .7, .8], 1., .3),
                ([1., .1, .1, .3, .7], .2, .8), ([.9, .8, .3, .2, .6], .01, 1.)]
        audit = Audit("pool")
        paths = []
        for end, (x, y, w) in enumerate(data, 1):
            result = audit.observe(x, y, w)
            paths.clear()
            for r in RATES:
                for seq in product(range(N), repeat=end):
                    mass = 1/(len(RATES)*N)
                    for left, right in zip(seq, seq[1:]):
                        mass *= r/N + (1-r)*(left == right)
                    if not mass:
                        continue
                    losses = fsum(b*(a[i]-t)**2 for (a, t, b), i in zip(data[:end], seq, strict=True))
                    paths.append(mass*exp(-2*losses))
            self.assertAlmostEqual(audit.bill, -log(fsum(paths))/2, places=12)
            self.assertAlmostEqual(result.best_path, -log(max(paths))/2, places=12)

    def test_swap_and_symmetry(self):
        rng = Random(21)
        pool = Audit("pool")
        for _ in range(192):
            xs = [rng.random() for _ in FLAT]
            out = pool.observe(xs, rng.random(), rng.random())
            self.assertAlmostEqual(out.forecast, 1-mixture([1-x for x in xs], out.distribution), places=11)
            self.assertGreaterEqual(out.forecast, min(xs)-1e-12)
            self.assertLessEqual(out.forecast, max(xs)+1e-12)
        with self.assertRaises(ValueError):
            pool.observe(xs, 0, 0)

    def test_unchanging_control(self):
        scores = Audit("equal")
        for _ in range(158):
            result = scores.observe([0., .1, .2, .6, .9], 1., 1.)
            self.assertEqual(result.distribution, FLAT)
            self.assertIsNone(result.best_path)
        self.assertAlmostEqual(scores.loss, scores.flat)

    def test_empty_and_invalid_inputs(self):
        self.assertEqual(label(1, 0, 0, 10, 5), (0.5, 0))
        y, w = label(1, 2, .5, 25, 10)
        self.assertAlmostEqual(y, INITIAL)
        self.assertAlmostEqual(w, 1/6)
        for bad in (0, -1, float("nan"), float("inf")):
            with self.assertRaises(ValueError):
                label(bad, 1, 1, 0, 1)
        with self.assertRaises(ValueError):
            mixture([1, 1], FLAT)
        with self.assertRaises(ValueError):
            Audit("pool").observe(list(FLAT), 1.1, 0)
        with self.assertRaises(ValueError):
            Audit("pool").observe(list(FLAT), 0, True)

    def test_missing_and_interrupted_sensor(self):
        rows = [dict(cgm=120+i%2, scale=1.) for i in range(LENGTH)]
        self.assertEqual(len(list(schedule(rows))), 191)
        rows[18]["cgm"] = None
        rows[40]["scale"] = .9
        for row in rows[41:]:
            row["scale"] = .9
        actual = [r[:3] for r in schedule(rows)]
        self.assertEqual(actual[:4], [(14, 0, 0), (33, 1, 0), (54, 2, 0), (66, 2, 1)])
        self.assertEqual(list(schedule([dict(cgm=120, scale=1.)]*LENGTH)), [])
        with self.assertRaises(ValueError):
            list(schedule(rows[1:]))
