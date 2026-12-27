from dataclasses import replace
from unittest import TestCase

from analyze import dataset
from band_analysis import FROZEN, SCORES, agreement, contrasts, pairs, stratum_totals, summarise
from band_check import tables
from band_runner import design, expanded
from test_band_check import fixture


class Study(TestCase):
    def test_only_the_frozen_contrasts(self):
        for plan in ("primary", "transfer", "freshS", "freshH", "stress"):
            self.assertEqual(contrasts(plan, False), (("onlineBand", "staticBand"), ("onlineBand", "adapt")))
            if plan.startswith("fresh"):
                self.assertRaises(ValueError, contrasts, plan, True)
            else:
                self.assertEqual(contrasts(plan, True), (("onlineBand", "trio"), ("staticBand", "trio")))
        self.assertRaises(ValueError, contrasts, "pilot", False)

    def test_primary_and_stress_with_standin_histories(self):
        for plan in ("primary", "stress"):
            previous = dataset(plan, "ablation")
            rename = {"adapt": "onlineBand", "ablation": "staticBand"}
            substitute = {replace(k, arm=rename[k.arm]): v for k, v in previous.items()}
            rows, report = summarise(plan, substitute, "onlineBand", "staticBand")
            if plan == "primary":
                self.assertEqual(len(rows), 549)
                self.assertTrue(report["gate"]["point_pass"])
                self.assertEqual(len(report["gate"]["checks"]), 14)
                self.assertEqual(len(report["warnings"]), 12)
            else:
                self.assertIsNone(report["gate"])
                self.assertEqual(len(report["timing"]), 16)
                self.assertEqual(len({r["scenario"] for r in rows}), 16)
                gap = next(r for r in rows if r["scenario"] == "gap" and r["metric"] == "coverage")
                self.assertAlmostEqual(gap["left"], 100*20/24)

    def test_ties_have_no_edit_advantage(self):
        previous = dataset("pilot", "ablation")
        values = {k: dict(previous[replace(k, arm="adapt", seed=101)]) for k in expanded(design("freshS"))}
        detail, report = summarise("freshS", values, "onlineBand", "staticBand")
        self.assertTrue(all(x["n_subjects"] == 2 and x["n_pairs"] == 16 for x in detail))
        self.assertTrue(all(x["difference"] == x["lo"] == x["hi"] == 0 for x in detail))
        self.assertEqual(sum(r["point_pass"] for r in report["gate"]["checks"]), 12)
        values[replace(design("freshS")[0], arm="staticBand")]["stimuli"] = "0"*64
        self.assertRaises(ValueError, pairs, "freshS", values, "onlineBand", "staticBand")

    def test_aggregate_unequal_denominators(self):
        task, _, evidence = fixture()
        a, b = tables(task, evidence["report"])
        s, c = stratum_totals("stub", [a], b)
        self.assertEqual(len(s), 1)
        self.assertEqual(len(c), 4)
        self.assertIsNone(c[1]["meanPinball"])
        self.assertLessEqual(c[0]["maxAbsolute"], c[0]["limit"])
        self.assertAlmostEqual(c[0]["meanPinball"], sum(b[0][k] for k in SCORES)/3/b[0]["scored"])
        self.assertRaises(ValueError, stratum_totals, "stub", [a], b[1:])

    def test_better_forecast_does_not_count_as_better_glucose(self):
        values, cells = {}, []
        for k in expanded(design("freshS"), ("onlineBand", "staticBand")):
            values[k] = dict(tir=90-int(k.arm == "onlineBand"), tbr70=0, tbr54=0,
                             edits=int(k.arm == "staticBand"), stimuli="same", coverage=100)
            cells.extend([dict(**vars(k), scored=50, **dict.fromkeys(SCORES, 1), **dict.fromkeys(FROZEN, 2))]*4)
        result = agreement("freshS", values, cells)
        self.assertEqual(len(result), 10)
        self.assertTrue(all(x["lowerLossAndWorse"] == 16 and x["lowerLossAndFewerWithoutWorse"] == 0 for x in result))
