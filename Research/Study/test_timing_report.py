from dataclasses import asdict
import unittest

from metrics import Case
from review_bound import model
from timing_audit import counts, grid
from timing_report import joined, record, STABLE, timing_limits


class TestTimingReport(unittest.TestCase):
    def setUp(self):
        self.case = Case("memory", 301, 9201, "stable", "bound")
        self.models = model()[0]
        self.events = [dict(**asdict(self.case), day=day, locked=0, early=0, up="", down="",
                            invitation="omitted", invited=0, potential="stable", actual="none", missed=0,
                            **grid([110]*288, False)) for day in range(1, 6)]
        self.reference = dict(sha256="0"*64, edits=0, locks=0, blocked=0,
                              reviews_up=0, reviews_down=0, reviews_blocked=0, reviews_stable=5,
                              reviews_inadequate=0, reviews_limit=0, coverage=100., tir=100.)
        self.row = dict(**asdict(self.case), sha256="1"*64, daily_sha256="0"*64, **counts(self.events))
        self.raw = {k: str(v) for k, v in self.row.items()}

    def test_strict_identity(self):
        merged = joined(self.case, self.raw, self.events, self.reference)
        self.assertEqual(merged["tir"], 100)
        self.assertEqual(merged["invited"], 0)
        self.assertEqual(merged["reviews_stable"], 0)
        self.assertEqual(self.reference["reviews_stable"], 5)
        for key, changed in (("subject", "302"), ("daily_sha256", "9"*64), ("lead_15", "4"),
                             ("sha256", "9"*65), ("early_idle", "1")):
            with self.assertRaises(ValueError):
                joined(self.case, {**self.raw, key: changed}, self.events, self.reference)

    def test_rank_strictly_separate(self):
        item = {k: str(v) for k, v in self.events[0].items()}
        self.assertEqual(record(item, self.case, self.models)["early"], 0)
        with self.assertRaises(ValueError):
            record(dict(item, up="7"), self.case, self.models)
        hybrid = Case("memory", 301, 9201, "stable", "hybrid")
        updated = dict(item, policy="hybrid", up=str(self.models["up"]["threshold"]),
                       down=str(self.models["down"]["threshold"]-1))
        with self.assertRaises(ValueError):
            record(updated, hybrid, self.models)
        self.assertEqual(record(dict(updated, early="1"), hybrid, self.models)["early"], 1)

    def test_two_distinct_costs(self):
        keep = {k: dict(equal=8, higher=0, lower=0) for k in STABLE}
        cheaper = dict(difference=-1, hi=0, higher=0)
        alone = dict(**keep, invited=dict(difference=.5, lower=0), short=cheaper)
        other = dict(**keep, invited=cheaper)
        result = timing_limits(other, alone)
        self.assertTrue(result["passed"])
        self.assertFalse(result["intervals"])
        self.assertFalse(timing_limits(dict(other, invited=dict(cheaper, difference=0)), alone)["passed"])
        self.assertFalse(timing_limits(other, dict(alone, short=dict(cheaper, difference=0)))["passed"])
        with self.assertRaises(ValueError):
            timing_limits(dict(other, tir=dict(equal=7, higher=1, lower=0)), alone)
        with self.assertRaises(ValueError):
            timing_limits(other, dict(alone, short=dict(cheaper, higher=1)))


if __name__ == "__main__":
    unittest.main()
