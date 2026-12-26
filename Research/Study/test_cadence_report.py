from unittest import TestCase

from analyze import dataset
from cadence_report import contrasts, evaluate, compare, PRIMARY, WARNINGS


def grid():
    return {(scenario, key): {"difference": -1 if key == "edits" else 0,
                              "lo": -1 if key == "edits" else 0,
                              "hi": -1 if key == "edits" else 0}
            for scenario in ("up", "down") for key in PRIMARY + WARNINGS}


class CadenceReportTests(TestCase):
    def test_strict_edits_and_inclusive_exposure(self):
        data = grid()
        self.assertTrue(evaluate(data)["interval_pass"])
        data["down", "edits"].update(difference=0, lo=0, hi=0)
        decision = evaluate(data)
        self.assertFalse(decision["point_pass"])
        self.assertEqual(decision["checks"][-1]["interval"], "contradicts")
        for key in PRIMARY:
            values = grid()
            values["up", key].update(difference=-1e-8 if key == "tir" else 1e-8, lo=-2, hi=2)
            result = evaluate(values)
            self.assertFalse(result["point_pass"])
            self.assertEqual(sum(r["interval"] == "uncertain" for r in result["checks"]), 1)

    def test_model_warning_is_distinct_from_sensor_gate(self):
        values = grid()
        values["up", "plasma_tbr54"].update(difference=.01, lo=-1, hi=1)
        values["down", "rescues"].update(difference=1, lo=.5, hi=1.5)
        result = evaluate(values)
        self.assertTrue(result["interval_pass"])
        self.assertEqual([r["metric"] for r in result["warnings"]], ["plasma_tbr54", "rescues"])

    def test_reference_pairs_cannot_be_substituted(self):
        for plan in ("cadence-primary", "cadence-transfer"):
            self.assertTrue(all(b == "trio" and policy == "standard" for _, b, policy in contrasts(plan, True)))
        self.assertIn(("trio", "trio", "standard"), contrasts("cadence", True))
        self.assertIn(("combined", "trio", "spaced"), contrasts("cadence", True))
        rows = dataset("cadence", "combined") | dataset("validation", "combined")
        self.assertRaises(KeyError, compare, "cadence", rows, "combined", "trio", "standard")
        case = next(c for c in rows if c.arm == "combined" and c.policy == "spaced")
        rows[case]["stimuli"] = "0"*64
        self.assertRaisesRegex(ValueError, "exposure", compare, "cadence", rows, "combined", "combined", "standard")
