from __future__ import annotations

import base64
import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from curves import checked, compact, expand, pack, start_minute, zones
from files import DEST, SCENARIOS, deliver, encode, read
from study import build


def bundle(name):
    text = read(DEST/(name+".js")).decode()
    return json.loads(text.split(" = ", 1)[1][:-2])


def decode(group, key, tag):
    return json.loads(gzip.decompress(base64.b64decode(group["cases"][key][tag], validate=True)))


class DataTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.main = build()
        cls.profiles = bundle("primary")

    def test_primary_criteria_unchanged(self):
        results = self.main["results"]
        gates = [s for series in results.values() for s in series.values() if "point" in s]
        self.assertEqual((len(gates), sum(i["point"] for i in gates),
                          sum(i["interval"] == "meets" for i in gates)), (14, 12, 7))
        self.assertTrue(all(not results["down-"+p]["tir"]["point"] for p in ("fixed", "standard")))
        self.assertTrue(all("point" not in results[k]["tir"] for k in ("stable-fixed", "pulseUp-fixed")))

    def test_response_clocks_and_measurement_ceiling(self):
        for name, at12, at24, at48, accessible in [
            ("up", [1, 1], [28, 3], [32, 10], 17), ("down", [3, 16], [29, 18], [32, 26], 32)
        ]:
            pairs = list(self.main["responses"][name].values())
            self.assertEqual(sum(p["adapt"][1] and p["trio"][1] for p in pairs), accessible)
            for h, counts in [(12, at12), (24, at24), (48, at48)]:
                self.assertEqual([sum(p[a][0] is not None and p[a][0] <= h*12 for p in pairs)
                                  for a in ("adapt", "trio")], counts)

    def test_sustained_signals_against_both_cohorts(self):
        for data, direction, expected in [
                ("responses", "up", (16, 0, 17, 0, 9, 0)),
                ("responses", "down", (27, 2, 28, 6, 27, 2)),
                ("secondResponses", "up", (4, 1, 7, 1, 2, 1)),
                ("secondResponses", "down", (13, 2, 13, 2, 10, 2))]:
            pairs = list(self.main[data][direction].values())
            common = [p for p in pairs if p["adapt"][1] and p["trio"][1]]
            counts = tuple(sum(p[a][2] is not None and p[a][2] <= h*12 for p in cohort)
                           for cohort, h in ((pairs, 24), (pairs, 48), (common, 24))
                           for a in ("adapt", "trio"))
            self.assertEqual(counts, expected)

    def test_diagnostic(self):
        test = self.main["diagnostic"]
        row = test["primary"]["009/4104"]["pulseDown"][0]
        self.assertEqual([r[:4] for r in row],
                         [[1050, 65, 0, 325], [1075, 70, 0, 295], [1285, 90, 30, 65]])
        for plan, target, low, rescues in [("primary", 1075, 50, 0), ("transfer", 265, 115, 3)]:
            samples = [v["pulseDown"][0] for v in test[plan].values()]
            self.assertEqual([sum(a[1][k]-a[0][k] for a in samples) for k in (0, 1, 8)], [target, low, rescues])

    def test_schedule_totals(self):
        down = self.main["calendar"]["down"]
        self.assertEqual(down["combined-spaced"], [4, 61480, 1975, 150, 47])
        self.assertEqual(down["combined-standard"], [7, 61595, 1755, 155, 44])
        self.assertEqual(down["trio-spaced"], [5, 62160, 2315, 330, 54])
        self.assertEqual(down["trio-standard"], [9, 62150, 1830, 255, 40])

    def test_deadlines_and_changes_are_distinct(self):
        self.assertEqual(self.main["reviews"][15]["all"], [782, 776, 20, 28])
        self.assertEqual(self.main["reviews"][10]["all"], [23, 36, 20, 28])
        self.assertEqual(self.main["edits"]["stable"], {"on": 0, "off": 1, "trio": 3})
        self.assertEqual(self.main["edits"]["pulseUp"], {"on": 7, "off": 3, "trio": 4})

    def test_elapsed_time_and_local_clock_are_separate(self):
        for plan, subject, seed, start in (("primary", 3, 4101, 0), ("validation", 202, 9101, 255),
                                            ("cadence", 202, 9101, 255), ("coordination", 308, 9201, 1315),
                                            ("offset", 401, 9302, 95), ("transfer", 101, 8102, 720)):
            self.assertEqual(start_minute(plan, subject, seed), start)

    def test_exact_pulse_recovery_case_in_asset(self):
        a, b = decode(self.profiles, "009/4104", "pulseDown-fixed")
        diff = sum(5*((x == 2)-(y == 2)) for x, y in zip(zones(a, "sensor")[288:576],
                                                           zones(b, "sensor")[288:576], strict=True))
        self.assertEqual(diff, -235)
        self.assertEqual(len(expand(b["factors"])), 1728)

    def test_reverse_low_signal_is_preserved_in_both_channels(self):
        a, b = decode(bundle("validation"), "202/9101", "down-standard")
        self.assertEqual([5*(sum(v < 2 for v in zones(a, s))-sum(v < 2 for v in zones(b, s)))
                          for s in ("sensor", "model")], [-25, 130])

    def test_zone_boundaries_and_gaps_are_exact(self):
        self.assertEqual(zones({"cgm": [None, 53, 54, 69, 70, 180, 181]}, "sensor"), [None, 0, 1, 1, 2, 2, 3])
        self.assertEqual(expand(compact([1, 1, 2, 2, 1]), 5), [1, 1, 2, 2, 1])
        for bad in ([], [[1, 1]], [[0, 1], [1, 1]], [[0, 1], [9, 2]]):
            with self.assertRaises(ValueError):
                expand(bad, 5)

    def test_counts_by_signal_match_published_days(self):
        for s in SCENARIOS:
            tag = s+"-standard"
            a, b = self.main["edits"][s]["on"], self.main["edits"][s]["trio"]
            decoded = [decode(self.profiles, key, tag) for key in self.profiles["cases"]]
            self.assertEqual([sum(len(p[i]["edits"]) for p in decoded) for i in (0, 1)], [a, b])
            for signal in ("model", "sensor"):
                days = self.main["clocks"][tag]
                self.assertEqual(days[signal+"0"], [sum(days[signal+str(k)][i] for k in range(1, 7))
                                                    for i in range(16)])

    def test_standalone_js_and_changed_inputs(self):
        with self.assertRaises(ValueError):
            checked(b"changed", {"name": "0"*64}, "name")
        self.assertNotIn("<", encode({"text": "</script>"}))
        self.assertEqual(pack({"a": 1}), pack({"a": 1}))
        with TemporaryDirectory() as temp:
            path = Path(temp)
            deliver("example.js", "result", [1], write=True, dest=path)
            with self.assertRaises(ValueError):
                deliver("example.js", "result", [2], dest=path)
