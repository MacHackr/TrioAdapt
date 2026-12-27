from dataclasses import replace
from math import inf, nan, nextafter
from unittest import TestCase

from factor_analysis import EXPECTED, KEYS, aggregate, basis, methods
from factor_bounds import DOWN, HORIZONS, LEARNING, LIMITS, UP, Bound, Observation, contrast, summarize
from factor_verify import verify_counts, witness
from metrics import Case


def event(arm="adapt", subject=3, prior=1., hours=None, scenario="up", seed=4101):
    case = Case(arm, subject, seed, scenario, "fixed")
    row = dict(response_h=hours, pre_factor=prior, last_factor=1., stimuli="drive")
    for h in (24, 48, 72, 144):
        row[f"hit{h}"] = int(hours is not None and hours <= h)
    return Observation.measure(case, row)


def text(table):
    return [{k: "" if v is None else str(v) for k, v in row.items()} for row in table]


class BoundTests(TestCase):
    def test_scale_source_and_population(self):
        self.assertIn("Trio/Sources/Models/Preferences.swift", basis())
        self.assertEqual(sum(EXPECTED.values()), 3536)
        self.assertNotIn("adapt", methods("coordination"))
        self.assertEqual(methods("stress"), LEARNING)
        self.assertRaises(ValueError, methods, "pilot")
        self.assertRaises(ValueError, Bound.measure, "logarithmic", "up", 1.)
        self.assertRaises(ValueError, Bound.measure, "adapt", "stable", 1.)

    def test_machine_neighbours_against_the_original_rolling_clock(self):
        for arm in LIMITS:
            for scenario in UP + DOWN:
                probe = Bound.measure(arm, scenario, 1)
                pivot = probe.limit / probe.target
                lower = nextafter(nextafter(pivot, -inf), -inf)
                upper = nextafter(nextafter(pivot, inf), inf)
                states = []
                for prior in (lower, nextafter(pivot, -inf), pivot, nextafter(pivot, inf), upper):
                    with self.subTest(arm=arm, event=scenario, median=prior):
                        trial = Bound.measure(arm, scenario, prior)
                        limit, exists = witness(arm == "trio", prior, scenario)
                        self.assertEqual((trial.limit, trial.accessible), (limit, exists))
                        states.append(trial.accessible)
                self.assertEqual({True, False}, set(states))
        self.assertTrue(Bound.measure("trio", "strongUp", 1).accessible)
        self.assertFalse(Bound.measure("trio", "strongUp", nextafter(1., inf)).accessible)
        self.assertTrue(Bound.measure("trio", "down", .8).accessible)

    def test_impossible_exposure_or_timing(self):
        for p in (0., -.2, .6999, 1.20001, nan, inf):
            self.assertRaises(ValueError, event, "trio", 3, p)
        for t in (0., 5.9, 8.001, 144.1, nan, inf):
            self.assertRaises(ValueError, event, hours=t)
        self.assertRaisesRegex(ValueError, "reachable", event, "adapt", 3, 1.39, 38)
        self.assertRaisesRegex(ValueError, "reachable", event, "trio", 3, .71, 6, "down")
        for task, end in HORIZONS.items():
            value = event(scenario=task, hours=end)
            self.assertTrue(value.hit(end))
            self.assertRaises(ValueError, event, hours=end+1/12, scenario=task)

    def test_late_events_remain_distinct_from_structurally_excluded_and_missing(self):
        values = [event(prior=1.4), event(hours=24), event(hours=24+1/12), event()]
        early, late = (summarize(values, hours) for hours in (24, 144))
        self.assertEqual(early, dict(n=4, profiles=1, excluded=1, accessible=3,
                                     hits=1, later=1, open_without_hit=1))
        self.assertEqual(late, dict(early, later=0, hits=2))
        self.assertRaises(ValueError, values[0].hit, 6)
        self.assertRaises(ValueError, summarize, [], 24)

    def test_all_four_partitions_and_signed_contributions(self):
        pairs = [(event(subject=3, hours=12), event("trio", 3)),
                 (event(subject=4, prior=1.4), event("trio", 4, hours=6)),
                 (event(subject=5, hours=30), event("trio", 5, prior=1.1)),
                 (event(subject=6, prior=1.4), event("trio", 6, prior=1.1))]
        early = contrast(pairs, 24)
        self.assertEqual([early[x] for x in ("both", "method_only", "trio_only", "neither")], [1]*4)
        self.assertEqual([early[x] for x in ("difference_pp", "common_part_pp", "other_part_pp")], [0, 25, -25])
        self.assertEqual(early["conditional_method_pct"], 100)
        self.assertEqual(early["conditional_trio_pct"], 0)
        self.assertEqual(contrast(pairs, 144)["difference_pp"], 25)
        self.assertIsNone(contrast(pairs[1:], 24)["conditional_trio_pct"])
        self.assertRaises(ValueError, contrast, [(pairs[0][0], pairs[1][1])], 24)
        self.assertRaises(ValueError, contrast, [(pairs[0][0], replace(pairs[0][1], stimuli="changed"))], 24)

    def test_repeated_offset_counts_profiles_once_and_an_independent_counter_detects_changes(self):
        a = [event("combined", 401, seed=k, hours=23) for k in (9301, 9302)]
        b = [event("trio", 401, seed=k, prior=1.12) for k in (9301, 9302)]
        left, right = ({x.case: x for x in items} for items in (a, b))
        summaries, paired = aggregate("offset", left, right)
        self.assertEqual(len(paired), len(KEYS)*3)
        self.assertEqual(paired[0]["profiles"], 1)
        self.assertEqual(paired[0]["n"], 2)
        self.assertIsNone(paired[0]["conditional_method_pct"])
        inputs, other = ({x.case: text([x.record()])[0] for x in items} for items in (a, b))
        self.assertEqual(verify_counts(text(summaries), inputs), verify_counts(text(paired), inputs, other))
        paired[-1]["other_part"] += 1
        self.assertRaises(ValueError, verify_counts, text(paired), inputs, other)
        summaries[0]["hits"] = 0
        self.assertRaises(ValueError, verify_counts, text(summaries), inputs)

    def test_six_hour_challenge_keeps_two_labelled_endpoints(self):
        case = event(scenario="briefDown", hours=6)
        rows, _ = aggregate("stress", {case.case: case})
        self.assertEqual([r["period"] for r in rows], list(KEYS))
        self.assertTrue(all(r["hours"] == 6 and r["hits"] == 1 for r in rows))
