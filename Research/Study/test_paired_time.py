from dataclasses import replace
from unittest import TestCase

import numpy as np

from metrics import DAY, WINDOW, timing
from paired_time import (CHECKS, N, Observed, blocks, clocks, factor_times, first_difference,
                         locations, ticks)


def observed(value=120., factor=1.):
    return Observed(np.full(N, value), np.full(N, value+.25), np.full(N, factor), np.zeros(N))


class PairedClocksTests(TestCase):
    def test_exact_bounds_and_windows_at_tail(self):
        clean = clocks([10]*N, 10)
        self.assertEqual((clean["permanent"], clean["restricted"], clean["first_pass"]), (0, 0, 72))
        self.assertEqual(clean["windows"], N-71)
        self.assertTrue(all(clean[f"by{h}"] == 1 for h in CHECKS))
        last = clocks([0.]*(N-15)+[10.01]*15, 10)
        self.assertEqual((last["violations"], last["last_miss"], last["permanent"]), (1, N, None))
        self.assertEqual((last["relapse"], last["unresolved"], last["restricted"]), (1, 1, N))
        exact = clocks([20]*58+[21]*14, 20)
        self.assertEqual(exact["clean"], 1)
        self.assertIsNone(exact["by24"])
        late = clocks([21]*15+[20]*58, 20)
        self.assertEqual((late["first_pass"], late["permanent"], late["relapse"]), (73, 73, 0))
        self.assertEqual(late["violations"], 1)
        persistent = clocks([20]*(N-DAY), 5)
        self.assertIsNone(persistent["first_pass"])
        self.assertEqual((persistent["by120"], persistent["relapse"], persistent["restricted"]), (0, 0, N-DAY))

    def test_independent_explicit_window_enumeration(self):
        g = np.random.default_rng(20261230)
        for rate in (.07, .19, .23, .95):
            x = np.where(g.random(N) < rate, 11., 0.)
            evaluations = [(j, sum(x[j-WINDOW:j] <= 10) >= 58) for j in range(WINDOW, N+1)]
            ok = [j for j, b in evaluations if b]
            violations = [j for j, b in evaluations if not b]
            y = clocks(x, 10)
            self.assertEqual(y["first_pass"], min(ok, default=None))
            self.assertEqual(y["violations"], len(violations))
            expected = 0 if not violations else next((j for j in ok if j > max(violations)), None)
            self.assertEqual(y["permanent"], expected)

    def test_identical_low_trajectories_remain_an_adverse_counterexample(self):
        x = observed(52.)
        self.assertTrue(all(m["clean"] for m in locations("down", x, x)))
        rows = list(blocks(x, x))
        self.assertEqual(len(rows), 24)
        self.assertEqual(sum(r["cgm_below54"] for r in rows), N)
        self.assertEqual(sum(r["stable_plasma_below70"] for r in rows), N)
        self.assertEqual(sum(r["cgm_inside"] for r in rows), 0)

    def test_pulse_beginning_and_first_unaffected_day(self):
        changed, stable = observed(100.), observed(110.)
        changed.cgm[:DAY] = 220
        changed.rescue[DAY] = 1
        raw = list(locations("pulseUp", changed, stable))
        self.assertEqual(len(raw), 6)
        self.assertTrue(all(x["begin"] == DAY and x["ticks"] == N-DAY for x in raw))
        self.assertTrue(all(x["absolute"] == 10 and x["difference"] == -10 for x in raw))
        self.assertEqual([x["clean"] for x in raw], [0, 1, 1, 0, 1, 1])
        bins = list(blocks(changed, stable))
        self.assertEqual(bins[3]["rescues"], 0)
        self.assertEqual(bins[4]["rescues"], 1)
        self.assertEqual(bins[4]["begin"], DAY)
        self.assertEqual(bins[4]["cgm_inside"], WINDOW)
        self.assertEqual(bins[3]["cgm_inside"], 0)
        self.assertRaises(ValueError, list, locations("stable", changed, stable))

    def test_prior_factor_drift_and_time_aligned_control_can_disagree(self):
        a, b = observed(120, 1.15), observed(120, 1.15)
        prior = timing("pulseUp", a.factor.tolist(), 1.)
        item = factor_times("pulseUp", a, b, prior)
        self.assertEqual(item["prior_response"], WINDOW)
        self.assertIsNone(item["twin_response"])
        self.assertIsNone(item["prior_return"])
        self.assertEqual(item["twin_return"], WINDOW)
        prior["hit24"] = 0
        self.assertRaises(ValueError, factor_times, "pulseUp", a, b, prior)
        self.assertRaises(ValueError, factor_times, "stable", a, b, prior)
        self.assertEqual(ticks(6+1/12), 73)
        for x in (4., 6.01, 145., float("nan")):
            self.assertRaises(ValueError, ticks, x)

    def test_strictly_observed_and_ordered(self):
        for v in ([-1]*100, [np.inf]*100, [np.nan]*100, [2]*71, [[2]*72]):
            self.assertRaises(ValueError, clocks, v, 10)
        self.assertRaises(ValueError, clocks, [0]*100, 8)
        x = observed()
        self.assertRaises(ValueError, replace, x, rescue=np.zeros(N-1))
        self.assertRaises(ValueError, replace, x, cgm=np.full(N, np.nan))
        self.assertRaises(ValueError, replace, x, factor=np.zeros(N))
        self.assertRaises(ValueError, replace, x, plasma=np.zeros(N))
        self.assertRaises(ValueError, replace, x, rescue=np.full(N, 2))
        self.assertRaises(ValueError, x.absolute, 1, N+1)
        self.assertEqual(first_difference([1, 2, 4], [1, 2, 3]), 2)
        self.assertIsNone(first_difference([1], [1]))
        self.assertRaises(ValueError, first_difference, [1], [])
