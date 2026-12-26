"""Integrity checks, censoring, subject-level resampling and the zero-margin rule."""
import csv
from fractions import Fraction
from pathlib import Path
import tempfile
from unittest import TestCase

from analyze import RESULTS, compare, dataset, gate, timing
from campaign import cases, write_summary
from inference import (INTERVALS, Pair, check_row, count_at, describe_timing, estimate,
                       exact, grouped, load)


class IntegrityTests(TestCase):
    @classmethod
    def setUpClass(cls):
        with (RESULTS / "Pilot/selected.csv").open(newline="") as stream:
            cls.rows = list(csv.DictReader(stream))
        cls.design = cases("pilot", ["adapt", "ablation"])

    def test_exact_planned_set_including_order_independence(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work) / "probe.csv"
            write_summary(path, self.rows[::-1])
            self.assertEqual(set(load(path, self.design)), set(self.design))
            self.assertRaises(ValueError, load, path, self.design + self.design[:1])
            for bad in (self.rows[:-1], [self.rows[1]] + self.rows[1:],
                        [dict(self.rows[0], seed="987")] + self.rows[1:]):
                write_summary(path, bad)
                self.assertRaises(ValueError, load, path, self.design)
            path.write_text("arm,seed,arm\nadapt,123,trio\n")
            self.assertRaises(ValueError, load, path, self.design)

    def test_schema_numerical_and_temporal_invariants(self):
        row = self.rows[0]
        self.assertEqual(check_row(row)[0], self.design[0])
        for corrupt in (
                {"minimum": "1"}, {"sha256": "abc"}, {"stimuli": None}, {"plasma_cv": "inf"},
                {"coverage": "99"}, {"mean": "nan"}, {"edits": "-1"}, {"edits": "1"},
                {"reviews_stable": "1"}, {"longest_low_min": "6"}, {"tir": "101"},
                {"tar250": "100"}, {"plasma_tar180": "0"}, {"d3_tir": "0"},
                {"pre_factor": "0"}, {"final_relative": "1.987"}, {"false_shift": "1"},
                {"response_h": "5.5"}, {"response_h": "13.11"}, {"response_h": "146"},
                {"return_h": "22"}, {"hit24": ""}, {"hit48": "0"}):
            with self.subTest(corrupt=corrupt):
                self.assertRaises(ValueError, check_row, {**row, **corrupt})

    def test_mismatched_drives_or_coverage_cannot_be_paired(self):
        data = dataset("pilot", "trio")
        key = cases("pilot", ["trio"])[0]
        for change in ({"stimuli": "0" * 64}, {"coverage": 90}):
            self.assertRaises(ValueError, grouped, "pilot", {**data, key: {**data[key], **change}}, "adapt", "trio")

    def test_no_rounding_of_single_tick_or_exact_tie(self):
        a = exact({"coverage": 100, "tir": 100 * 1 / INTERVALS}, "tir")
        b = exact({"coverage": 100, "tir": 100 * 7 / INTERVALS}, "tir")
        self.assertEqual(a, Fraction(100, INTERVALS))
        self.assertEqual(7 * a - b, 0)
        self.assertRaises(ValueError, count_at, 98.125, INTERVALS)
        self.assertRaises(ValueError, count_at, 0, 0)


class InterpretationTests(TestCase):
    def test_subjects_resampled_as_whole_clusters(self):
        pairs = [Pair(p, s, {}, {}) for p in (1, 2) for s in (1, 2)]
        stats = estimate(pairs, [1, -1, 2, -2], [0] * 4)
        self.assertEqual((stats["lo"], stats["hi"], stats["profiles_equal"]), (0, 0, 2))
        self.assertEqual((stats["lower"], stats["higher"]), (2, 2))
        self.assertEqual(stats["min_case"], "002/2")
        self.assertEqual(stats["max_case"], "002/1")
        alt = estimate(pairs, [1, 1, -2, -2], [0] * 4)
        self.assertEqual((alt["lo"], alt["hi"]), (-2, 1))
        self.assertEqual(alt, estimate(pairs, [1, 1, -2, -2], [0] * 4))
        self.assertRaises(ValueError, estimate, pairs[:3], [0] * 3, [0] * 3)
        self.assertRaises(ValueError, estimate, [], [], [])

    def test_no_removal_of_censored_records(self):
        observed = [{"time": h} for h in (6, 12, None, None)]
        result = describe_timing(observed, "time", 24)
        self.assertEqual(result["at_risk"], 4)
        self.assertEqual(result["median_responders"], 9)
        self.assertEqual(result["restricted_mean"], 16.5)
        self.assertEqual(result["by24"], 2)
        self.assertIsNone(result["by48"])
        self.assertIsNone(describe_timing([], "time", 24)["restricted_mean"])
        self.assertRaises(ValueError, describe_timing, observed, "time", 6)

    def test_transient_distinguishes_nonreaction_and_recovery(self):
        data = [
            {"response_h": 12, "return_h": None, "final_relative": 1.2},
            {"response_h": None, "return_h": 6, "final_relative": 1.1},
            {"response_h": None, "return_h": None, "final_relative": 0.6}
        ]
        result = timing("pulseUp", data)
        self.assertEqual(result["detection"]["events"], 1)
        self.assertEqual(result["return_all"]["events"], 1)
        self.assertEqual(result["return_responders"]["at_risk"], 1)
        self.assertEqual(result["return_responders"]["events"], 0)
        self.assertEqual(result["no_hit_but_off_by_10pct_at_end"], 1)

    def test_conjunction_protects_both_directions_and_both_low_thresholds(self):
        def score(value):
            return {"difference": value, "lo": value, "hi": value}
        groups = {
            (scenario, mode, "nominal"): {
                "tir": score(0), "tbr70": score(0), "tbr54": score(0), "edits": score(-1)
            } for scenario in ("up", "down") for mode in ("fixed", "standard")
        }
        result = gate(groups)
        self.assertTrue(result["interval_pass"] and result["point_pass"])
        self.assertEqual(len(result["checks"]), 14)
        for group, metrics in groups.items():
            for name in metrics:
                if group[1] == "fixed" and name == "edits":
                    continue
                old = metrics[name]
                metrics[name] = score({"tir": -1e-10, "edits": 0}.get(name, 1e-10))
                self.assertFalse(gate(groups)["point_pass"])
                metrics[name] = old
        groups[("up", "fixed", "nominal")]["tir"]["lo"] = -0.01
        self.assertTrue(gate(groups)["point_pass"])
        self.assertFalse(gate(groups)["interval_pass"])

    def test_pilot_reproduces_aggregate_without_promoting_to_confirmation(self):
        detail, report = compare("pilot", dataset("pilot", "trio"), "adapt", "trio")
        failed = [x for x in report["gate"]["checks"] if not x["point_pass"]]
        self.assertEqual([(x["scenario"], x["metric"], x["difference"]) for x in failed], [("up", "edits", 0)])
        self.assertTrue(all(x["n_pairs"] == 4 and x["n_subjects"] == 2 for x in detail))
