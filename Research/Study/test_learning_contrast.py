from itertools import product
import unittest

from learning_contrast import (ARMS, COMPONENTS, PAIRS, WINDOWS, contrasts, measurements,
                               summarize, verify_triplet)


class LearningContrastTests(unittest.TestCase):
    def test_exact_six_world_equivalence(self):
        for x in product(range(3), repeat=6):
            e, k = dict(zip(ARMS, x[:3])), dict(zip(ARMS, x[3:]))
            parts = contrasts(e, k)
            self.assertEqual(parts["learning_extra"], x[0]-x[1]-x[3]+x[4])
            self.assertEqual(parts["other_extra"], x[1]-x[2]-x[4]+x[5])
            self.assertEqual(sum(parts[a+"_"+d] for a in ("learning", "other") for d in ("stable", "extra")),
                             x[0]-x[2])
            for term in COMPONENTS:
                self.assertEqual(parts["learning_"+term]+parts["other_"+term], parts["whole_"+term])

    def test_favorable_interaction_still_loses(self):
        event = dict(adapt=10, ablation=12, trio=15)
        stable = dict(adapt=5, ablation=10, trio=9)
        result = contrasts(event, stable)
        self.assertEqual(result["learning_extra"], 3)
        self.assertEqual(result["learning_observed"], -2)
        self.assertEqual(result["whole_observed"], -5)
        for values in (dict(event, adapt=-1), dict(event, adapt=1.5), dict(event, adapt=True), {"adapt": 1}):
            with self.assertRaises(ValueError):
                contrasts(values, stable)

    def test_reconstruct_and_reconcile_times(self):
        fields = {}
        for prefix in ("", "plasma_", *(f"d{i}_" for i in range(1, 7))):
            fields.update({prefix+k: value for k, value in dict(tir=50, tbr70=25, tbr54=12.5, tar180=25).items()})
        fields.update(edits=2, rescues=1.0)
        data = measurements(fields)
        self.assertEqual(set(data.keys()), set(WINDOWS))
        self.assertEqual(len(data), 34)
        self.assertEqual(data[6, "high180_min"], 360)
        self.assertEqual(data[0, "model_low54_min"], 1080)
        self.assertEqual(data[0, "target_min"], 4320)
        for bad in (dict(edited=1, edits=-1), dict(rescues=0.1), dict(d2_tir=25), dict(d3_tir=99),
                    dict(plasma_tar180=0), dict(plasma_tbr54=50), dict(tbr70=100)):
            with self.assertRaises(ValueError):
                measurements({**fields, **bad})

    def test_exogenous_and_past_evidence(self):
        event = {a: dict(stimuli="event", sha256=a+"e") for a in ARMS}
        stable = {a: dict(stimuli="stable", sha256=a+"k") for a in ARMS}
        evidence = {(a, t): dict((event if t else stable)[a], invariant="same", warmup=a)
                    for a in ARMS for t in (True, False)}
        verify_triplet(event, stable, evidence)
        for name in ("invariant", "warmup", "stimuli", "sha256"):
            broken = evidence.copy()
            broken["trio", False] = {**broken["trio", False], name: "different"}
            with self.assertRaises(ValueError):
                verify_triplet(event, stable, broken)
        broken = evidence.copy()
        del broken["adapt", True]
        with self.assertRaises(ValueError):
            verify_triplet(event, stable, broken)

    def test_profile_deletion_and_signs(self):
        rows = []
        zero = {k: 0 for k in ARMS}
        for s in range(8):
            for seed in range(2):
                fields = contrasts(dict(adapt=s, ablation=2+2*seed, trio=4), zero)
                rows.append(dict(plan="demo", subject=s, seed=seed, scenario="up", policy="fixed", day=1,
                                 metric="target_min", **fields))
        summaries, profiles = summarize(rows, 2)
        self.assertEqual(len(profiles), 8)
        self.assertEqual(len(summaries), len(PAIRS)*len(COMPONENTS))
        result = next(x for x in summaries if x["contrast"] == "learning" and x["term"] == "extra")
        self.assertEqual((result["positive"], result["zero"], result["negative"]), (8, 2, 6))
        self.assertEqual((result["profiles_positive"], result["profiles_zero"], result["profiles_negative"]), (4, 1, 3))
        self.assertEqual((result["omitted_cases"], result["omitted_min"], result["omitted_max"]), (14, 0, 14))
        for bad in (rows[:-1], [*rows, rows[-1]], [*rows[:-1], rows[0]], [*rows[:-1], dict(rows[-1], seed=2)]):
            with self.assertRaises(ValueError):
                summarize(bad, 2)


if __name__ == "__main__":
    unittest.main()
