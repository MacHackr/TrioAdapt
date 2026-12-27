from dataclasses import replace
import math
from unittest import TestCase

from metrics import Case
from offset_check import grid, need
from offset_outcomes import (CLOCKS, HOUR, START, contrasts, match, profile_counts, reading_plan,
                             summarize_errors)


def synthetic_rows():
    for c, t in reading_plan():
        base = math.log(1/grid(1., c.seed)[10]["hourly"])
        hidden = math.log(need(c.scenario, START+t*HOUR-1))
        bias = 0 if c.arm.endswith("Zero") else base
        yield dict(**vars(c), elapsed=t, target_bias=base, target_change=hidden, bias=bias, change=hidden,
                   spread=.1, bias_error=bias-base, change_error=0, total_error=bias-base)


class OffsetOutcomeTests(TestCase):
    def test_registered_comparisons(self):
        self.assertEqual(len(set(contrasts(False))), 24)
        self.assertEqual(len(set(contrasts(True))), 15)
        self.assertEqual(contrasts(True)[0], ("offset", "regime", "trio"))
        self.assertFalse(any(p == "offset-neutral" for p, _, _ in contrasts(True)))
        self.assertFalse(any("trio" in x for x in contrasts(False)))
        self.assertEqual(sum(p == "offset-neutral" for p, _, _ in contrasts(False)), 6)

    def test_same_profile_different_conditions(self):
        c = Case("regime", 401, 9301, "down", "standard")
        trials = {replace(c, subject=s, seed=k): dict(coverage=100, stimuli=str(s), k=k)
                  for s in CLOCKS for k in (9300, 9301, 9302)}
        args = ("regime", "down", "standard", 9302, 9301)
        pairs = match(trials, *args)
        self.assertEqual([x.subject for x in pairs], [401, 402, 403, 404])
        self.assertTrue(all(x.left["k"] == 9302 and x.right["k"] == 9301 for x in pairs))
        trials[c]["stimuli"] = "changed"
        self.assertRaises(ValueError, match, trials, *args)
        self.assertRaises(ValueError, match, trials, "trio", "down", "standard", 9302, 9300)

    def test_separate_interventions_from_opportunities(self):
        c = Case("trio", 401, 9301, "down", "standard")
        row = dict(edits=1, reviews_up=0, reviews_down=1, reviews_limit=0, reviews_blocked=2,
                   reviews_stable=1, reviews_inadequate=1, rescues=3, coverage=100)
        event, = profile_counts({c: row}, True)
        self.assertEqual((event["scheduled"], event["triggers"], event["edits"]), (5, 3, 1))
        self.assertEqual(event["unobserved"], 0)
        self.assertEqual(profile_counts({c: row}, False), [])
        self.assertRaises(ValueError, profile_counts, {c: dict(row, reviews_stable=2)}, True)

    def test_exact_pulse_boundary_and_single_warmup(self):
        rows = list(synthetic_rows())
        self.assertEqual(len(rows), 1728)
        warm = [r for r in rows if r["elapsed"] == 0]
        self.assertEqual(len(warm), 48)
        self.assertTrue(all(r["scenario"] == "stable" for r in warm))
        pulse = {r["elapsed"]: r["target_change"] for r in rows if r["scenario"] == "pulseUp"}
        self.assertEqual(pulse[24], math.log(1.25))
        self.assertEqual(pulse[48], 0.)
        simulated = {s: 1. for s in CLOCKS}
        initial, actual = summarize_errors(rows, simulated)
        self.assertEqual(len(initial), 12)
        self.assertEqual(len(actual), 1296)
        self.assertTrue(all(r["mae"] == 0 for r in actual if not r["arm"].endswith("Zero")))
        self.assertTrue(any(r["mae"] > 0 for r in actual if r["arm"].endswith("Zero")))
        self.assertRaises(ValueError, summarize_errors, rows[1:], simulated)
        self.assertRaises(ValueError, summarize_errors, [dict(rows[0], spread=-.01), *rows[1:]], simulated)
        self.assertRaises(ValueError, summarize_errors, [dict(rows[0], target_change=1), *rows[1:]], simulated)
