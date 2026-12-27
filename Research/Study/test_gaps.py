from unittest import TestCase
from collections import Counter

from gap_runner import previous
from gaps import CELLS, MODES, PLANS, SCHEDULES, history, missing, reproduce_events, sources
from metrics import DAY, LENGTH, START


def track(mask, n=LENGTH):
    return [dict(cgm=None if i in mask else 110 + i % 2, scale=1, factor=1, rescue=0)
            for i in range(n)]


class MissingnessTests(TestCase):
    def test_design(self):
        self.assertEqual(len(CELLS)*sum(len(sources(plan)) for plan in PLANS), 16640)
        self.assertEqual(sum(len(previous(p)) for p in PLANS), 280)
        for clock in range(0, 288, 17):
            variants = [missing(name, 3, 4101, clock) for name in SCHEDULES]
            self.assertEqual(len(set(variants)), 13)
            self.assertEqual(list(map(len, variants)), [0, 36, 36, 36, 36, 36, 144, 288, 1, 18, 23, 24, 48])
            for s in variants:
                self.assertTrue(all(START <= i < LENGTH for i in s))
                if len(s) == 36:
                    self.assertEqual(set(Counter((i-START)//DAY for i in s).values()), {6})
        self.assertEqual(sorted(missing("random", 3, 4101, 0))[:6], [594, 619, 631, 761, 772, 850])

    def test_timing(self):
        rows = track(set())
        events = reproduce_events(rows, "restart")
        self.assertEqual(events.index(1), 14)
        self.assertEqual(events.index(2), 146)
        for mode in MODES:
            self.assertEqual(events, reproduce_events(rows, mode))
        for pattern in ("once120", "once240"):
            rows = track(missing(pattern, 4, 4102, 0))
            for mode in MODES:
                values = reproduce_events(rows, mode)
                self.assertEqual(values.index(5), START+36+23)
                last = len(values)-1-values[::-1].index(5)
                self.assertEqual(values.index(2, last), last+147)

    def test_pair_and_dense(self):
        for mode in MODES:
            mask = missing("pair", 3, 4101, 0)
            events = reproduce_events(track(mask), mode)
            self.assertEqual(2 in events[min(mask):], mode != "restart")
            dense = missing("dense", 3, 4101, 0)
            values = reproduce_events(track(dense), mode)
            self.assertEqual(4 in values, mode != "restart")
            self.assertNotIn(2, values[min(dense):])

    def test_rejection(self):
        mask = missing("pair", 3, 4101, 0)
        rows = track(mask)
        events = reproduce_events(rows, "partial")
        checked = history(rows, events, mask, "partial")
        self.assertEqual(checked["frozen_after"], 1)
        self.assertEqual(checked["no_update_after"], 0)
        bad = events.copy()
        bad[min(mask)] = 2
        self.assertRaises(ValueError, history, rows, bad, mask, "partial")
        self.assertRaises(ValueError, history, rows, events, mask|{0}, "partial")
        rows[min(mask)]["factor"] = 1.1
        self.assertRaises(ValueError, history, rows, events, mask, "partial")

    def test_quality_failure_cannot_be_treated_as_missing(self):
        rows = track(set())
        for i in range(START, START+11):
            rows[i]["cgm"] = 116
        expected = reproduce_events(rows, "restart")
        for mode in MODES:
            self.assertEqual(reproduce_events(rows, mode), expected)
        self.assertNotIn(2, expected[START+8:START+145])
