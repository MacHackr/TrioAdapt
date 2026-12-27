from copy import deepcopy
from dataclasses import replace
from fractions import Fraction
from unittest import TestCase

from metrics import DAY, HOUR, WINDOW
from paired_tables import (absolute, clock, cohorts, describe, factors, one, reviews)
from paired_time import N
from test_paired_evidence import sample_group


class PairedSummaries(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c, _, cls.group = sample_group()

    def test_denominators_and_missed_events(self):
        timing = clock([0, 3*HOUR, None, DAY], DAY, (3, 12, 24, 48))
        self.assertEqual(timing["by3"], 2)
        self.assertEqual(timing["by24"], 3)
        self.assertIsNone(timing["by48"])
        self.assertEqual(timing["restricted"], (3*HOUR+2*DAY)/4)
        self.assertEqual(timing["median_observed"], 3*HOUR)
        self.assertEqual(timing["censored"], 1)
        empty = clock([None], DAY, (24,))
        self.assertEqual(empty["restricted"], DAY)
        self.assertIsNone(empty["median_observed"])
        self.assertRaises(ValueError, clock, [-1], DAY, (24,))
        self.assertRaises(ValueError, clock, [DAY+1], DAY, (24,))

    def test_clock_horizons_and_all_starting_conditions(self):
        c, group = self.c, self.group
        self.assertRaises(ValueError, list, cohorts("offset", {c:group}))
        report = describe("offset", {c:group, replace(c, seed=9302):group})
        expected = dict(forks=28, reviews=10, factors=12, blocks=96, distances=24, absolute=12)
        self.assertEqual({k:len(v) for k,v in report.items()}, {k:3*v for k,v in expected.items()})
        for rows in report.values():
            self.assertTrue(all(r["pairs"] == (2 if r["cohort"] == "offset" else 1) and
                                r["profiles"] == 1 for r in rows))
        d = one(report, "distances", scenario="up", level="cgm", limit=10, cohort="offset")
        self.assertEqual(d["clean"], 2)
        self.assertEqual(d["observed"], 2)
        self.assertEqual(d["restricted"], 0)
        self.assertEqual(d["horizon"], N)
        pulse = one(report, "absolute", scenario="pulseUp", window="first_post", cohort="offset")
        self.assertEqual(pulse["cgm_tir"], 100)
        self.assertEqual(pulse["cgm_absolute"], 5/DAY)
        f = one(report, "forks", scenario="pulseUp", policy="fixed", field="factor", cohort="offset-high")
        self.assertEqual(f["median_observed"], 5)
        self.assertEqual(f["at_sensor"], 0)
        self.assertEqual(f["by15min"], 0)
        self.assertEqual(f["by30min"], 1)

    def test_no_false_success_after_missed_response(self):
        group = deepcopy(self.group)
        r = one(group, "factors", scenario="pulseUp")
        r.update(twin_response=DAY, twin_return=None)
        stats = {"table": list(factors([group, self.group]))}
        back = one(stats, "table", scenario="pulseUp", scale="twin", event="return")
        self.assertEqual(back["responses"], 1)
        self.assertEqual(back["observed"], 1)
        self.assertEqual(back["censored"], 1)
        self.assertEqual(back["responses_and_return"], 0)
        hit = one(stats, "table", scenario="pulseUp", scale="twin", event="response")
        self.assertEqual(hit["by24"], 1)
        self.assertIsNone(hit["by48"])

    def test_selected_subgroups_keep_their_own_denominators(self):
        group = deepcopy(self.group)
        first = one(group, "reviews", scenario="pulseUp")
        first.update(first="up", changed=1, next_direction="down", next_day=4, edits=2,
                     daily_cgm_inside=DAY-1, daily_cgm_below70=1, daily_rescues=1)
        rows = {"table": list(reviews([group, self.group]))}
        sel = one(rows, "table", scenario="pulseUp", selected="changed")
        all_rows = one(rows, "table", scenario="pulseUp", selected="all")
        self.assertEqual(sel["cases"], 1)
        self.assertEqual(sel["delta_cgm_tir"], -100/DAY)
        self.assertEqual(sel["delta_cgm_tbr70"], 100/DAY)
        self.assertEqual(all_rows["delta_cgm_tir"], -50/DAY)
        self.assertEqual(all_rows["delta_rescues"], 1)
        self.assertEqual(all_rows["reversed"], 1)
        self.assertEqual(all_rows["next_down_4"], 1)
        absent = one(rows, "table", scenario="pulseUp", selected="down")
        self.assertEqual(absent["cases"], 0)
        self.assertIsNone(absent["delta_rescues"])
        self.assertIsNone(absent["daily_cgm_tir"])
        row = dict(self.group["blocks"][0], cgm_inside=WINDOW-1)
        self.assertEqual(absolute([row], WINDOW)["cgm_tir"], Fraction(100*(WINDOW-1), WINDOW))
