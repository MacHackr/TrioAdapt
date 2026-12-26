from copy import deepcopy
from unittest import TestCase

from ambiguity import (BOUNDS, PAIRS, PLANS, WINDOW, START, audit_evidence, measure,
                       quantize, sources, violation)


def reading(k, bias, target=120):
    return dict(step=k, firstPlasma=120., secondPlasma=float(target), firstInterstitial=120.,
                secondInterstitial=120. - bias, difference=bias, noise=0., observed=120, natural=quantize(120. - bias))


class AmbiguityTests(TestCase):
    def test_exact_matrix_and_rounding(self):
        planned = [case for plan in PLANS for case in sources(plan)]
        self.assertEqual(len(planned), 336)
        self.assertEqual(sum(len(PAIRS[c.scenario]) * len(BOUNDS) for c in planned), 4032)
        self.assertTrue(all(c.policy == "fixed" for c in planned))
        self.assertEqual([quantize(t) for t in (38, 40.5, 40.49, 100.5, 400.9)], [39, 41, 40, 101, 400])

    def test_signed_bounds(self):
        for sign in (-1, 1):
            self.assertIsNone(violation(sign * 20, sign * 18, 20))
            self.assertEqual(violation(sign * 21, sign * 19, 20), "amplitude")
            self.assertEqual(violation(sign * 20, sign * 17, 20), "slope")
            self.assertEqual(violation(sign * 21, sign * 18, 20), "both")

    def test_exclusion_and_censoring(self):
        points = [reading(0, 0), reading(1, 1, 69), reading(2, 2, 53), reading(3, 5, 51)]
        result = measure(points, 20)
        self.assertEqual(result["minutes"], 15)
        self.assertEqual(result["natural_min"], 5)
        self.assertEqual(result["hidden70_ticks"], 2)
        self.assertEqual(result["hidden54_ticks"], 1)
        self.assertEqual(result["stop"], "slope")
        self.assertIsNone(result["plasma_delta_60"])
        full = measure([reading(k, 0.) for k in range(WINDOW)], 5)
        self.assertEqual(full["minutes"], 72 * 60)
        self.assertEqual(full["censored"], 1)
        self.assertIsNone(full["natural_min"])
        self.assertEqual(full["plasma_delta_360"], 0)

    def test_equality_and_first_excluded_observation(self):
        base = [dict(plasma=120., noise=0., cgm=120)] * (START + 3)
        proof = dict(start=START, evidenceTicks=2, alternative="down",
                     points=[reading(0, 0), reading(1, 1), reading(2, 6)])
        self.assertEqual(audit_evidence(proof, "down", 0, base), proof["points"])
        for changed in ({"step": 8}, {"observed": 119}, {"noise": .1}, {"natural": 118},
                        {"secondInterstitial": 120.}, {"difference": 0.}, {"secondPlasma": float("nan")}):
            copy = deepcopy(proof)
            copy["points"][1].update(changed)
            with self.subTest(changed=changed):
                self.assertRaises(ValueError, audit_evidence, copy, "down", 0, base)
        proof["points"][-1] = reading(2, 4)
        self.assertRaisesRegex(ValueError, "excluded", audit_evidence, proof, "down", 0, base)
