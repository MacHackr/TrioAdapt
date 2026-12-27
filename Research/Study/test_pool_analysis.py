from dataclasses import replace
from unittest import TestCase

from analyze import dataset
from pool_analysis import compatibility, contrasts, pairs, summarise
from pool_math import EXPERTS
from pool_runner import design, expanded


class Comparisons(TestCase):
    def test_only_planned_contrasts(self):
        for plan in ("primary", "transfer", "freshS", "freshH"):
            self.assertEqual(contrasts(plan, False), (("pool", "equal"), ("pool", "adapt")))
            if plan.startswith("fresh"):
                with self.assertRaises(ValueError):
                    contrasts(plan, True)
            else:
                self.assertEqual(contrasts(plan, True), (("pool", "trio"), ("equal", "trio")))
        self.assertRaises(ValueError, contrasts, "pilot", False)

    def test_matches_independent_existing_evaluator(self):
        # Use older, previously scored histories as stand-ins. No synthetic controller is run by this test.
        original = dataset("primary", "ablation")
        renamed = {replace(c, arm={"adapt": "pool", "ablation": "equal"}[c.arm]): x
                   for c, x in original.items()}
        detail, report = summarise("primary", renamed, "pool", "equal")
        self.assertEqual(len(detail), 549)
        self.assertEqual(len(report["gate"]["checks"]), 14)
        self.assertEqual(len(report["warnings"]), 12)
        self.assertEqual(len(report["timing"]), 5)
        self.assertTrue(report["gate"]["point_pass"])

    def test_fresh_layout_keeps_all_seeds_in_their_profile(self):
        fake = {}
        original = dataset("pilot", "ablation")
        for task in expanded(design("freshS")):
            fake[task] = dict(original[replace(task, arm="adapt", seed=101+task.seed%2)])
        detail, report = summarise("freshS", fake, "pool", "equal")
        self.assertTrue(all(x["n_subjects"] == 2 and x["n_pairs"] == 16 for x in detail))
        self.assertTrue(all(x["difference"] == x["lo"] == x["hi"] == 0 for x in detail))
        self.assertEqual(sum(r["point_pass"] for r in report["gate"]["checks"]), 12)
        fake[replace(design("freshS")[0], arm="equal")]["stimuli"] = "0"*64
        self.assertRaises(ValueError, pairs, "freshS", fake, "pool", "equal")

    def test_smaller_proxy_can_hide_worse_glucose(self):
        values, scores = {}, []
        for key in expanded(design("freshS"), ("pool", "equal")):
            values[key] = dict(tir=90-int(key.arm == "pool"), tbr70=0, tbr54=0,
                               edits=int(key.arm == "equal"), stimuli="same", coverage=100)
            scores.append(dict(**vars(key), loss=1, uniform=2, bound=3, bestPath=4, hours=135, segments=2,
                               **{"avg_"+k: .2 for k in EXPERTS}))
        for result in compatibility("freshS", values, scores):
            self.assertEqual(result["lowerLossAndWorse"], 16)
            self.assertEqual(result["lowerLossAndFewerWithoutWorse"], 0)
