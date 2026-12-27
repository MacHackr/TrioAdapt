from dataclasses import replace
from itertools import product
import unittest

from learning_contrast import ARMS, EVENTS, POLICIES
from learning_report import calculate
from metrics import Case


def example():
    data, proofs = {}, {}
    same = {}
    for prefix in ("", "plasma_", *(f"d{i}_" for i in range(1, 7))):
        same.update({prefix+k: value for k, value in dict(tir=50, tbr70=25, tbr54=12.5, tar180=25).items()})
    for arm, subject, scenario, policy in product(ARMS, range(201, 209), (*EVENTS, "stable"), POLICIES):
        c = Case(arm, subject, 9101, scenario, policy)
        ids = dict(stimuli=str(subject)+scenario, sha256=c.key)
        edits = int(policy == "standard" and (arm != "adapt" or scenario == "pulseUp"))
        data[c] = dict(same, **ids, rescues=int(scenario == "pulseDown"), edits=edits)
        proofs[c] = dict(ids, invariant=str(subject), warmup=str(subject)+arm)
    return data, proofs


class ReportTests(unittest.TestCase):
    def test_denominators_and_a_constant_control_reused_across_events(self):
        rows, profiles, summaries = calculate("validation", *example())
        self.assertEqual(len(rows), 34*8*8)
        self.assertEqual(len(rows), len(profiles))
        self.assertEqual(len(summaries), 34*8*9)
        effects = {s["scenario"]: s["total"] for s in summaries
                   if s["metric"] == "edits" and s["policy"] == "standard"
                   and s["contrast"] == "whole" and s["term"] == "extra"}
        self.assertEqual(effects, dict(up=0, down=0, pulseDown=0, pulseUp=8))
        direct = [s for s in summaries if s["contrast"] == "whole" and s["term"] == "observed"
                  and s["metric"] == "edits" and s["policy"] == "standard" and s["scenario"] == "up"]
        self.assertEqual(direct[0]["total"], -8)
        self.assertEqual(direct[0]["omitted_min"], -7)

    def test_wrong_arms_stimuli_and_fixed_edits(self):
        data, proofs = example()
        key = next(iter(data))
        with self.assertRaises(ValueError):
            calculate("validation", data, {c: row for c, row in proofs.items() if c != key})
        with self.assertRaises(ValueError):
            calculate("validation", data, {**proofs, key: dict(proofs[key], invariant="mismatch")})
        with self.assertRaises(ValueError):
            calculate("validation", {**data, key: dict(data[key], edits=1)}, proofs)
        wrong = replace(key, arm="combined")
        data[wrong], proofs[wrong] = data.pop(key), proofs.pop(key)
        with self.assertRaises(ValueError):
            calculate("validation", data, proofs)

    def test_group_mix(self):
        with self.assertRaises(ValueError):
            calculate("primary", *example())


if __name__ == "__main__":
    unittest.main()
