from copy import deepcopy
from subprocess import CompletedProcess
from unittest import TestCase
from unittest.mock import patch

from analyze import dataset, RESULTS
from forecast_diagnostic import MAXIMUM, MINUTES, check, from_table, needed, observe, summarize


def records(n=250):
    return [{"minutes": m, "observations": n, "adjustedAbsolute": n * 2.5, "baselineAbsolute": n * 4,
             "baselineOver20": 0, "adjustedOver20": 0} for m in MINUTES]


class ForecastDiagnosticTests(TestCase):
    def test_strict_error_totals_and_clock(self):
        check(records())
        self.assertRaises(ValueError, check, records()[:-1])
        for item in ({"minutes": 30}, {"observations": 0}, {"observations": MAXIMUM + 1},
                     {"baselineOver20": 60}, {"baselineAbsolute": float("nan")},
                     {"adjustedOver20": True}, {"extra": 1}):
            values = records()
            values[1].update(item)
            with self.subTest(item=item):
                self.assertRaises(ValueError, check, values)

    def test_observer_must_reproduce_uninstrumented_world(self):
        with patch("forecast_diagnostic.subprocess.run", return_value=CompletedProcess([], 0, b"tampered", b"[]")):
            self.assertRaisesRegex(ValueError, "trajectory", observe, "", needed()[0], "0" * 64)

    def test_each_virtual_profile_has_equal_weight(self):
        series = {case: records() for case in needed()}
        series[needed()[0]] = records(1)
        series[needed()[0]][0]["adjustedAbsolute"] = 10.5
        row = summarize(series)[0]
        self.assertEqual(row["observations"], 1751)
        self.assertEqual(row["left"], (7*2.5 + 10.5) / 8)
        self.assertEqual(row["difference"], -0.5)
        series.pop(needed()[0])
        self.assertRaises(ValueError, summarize, series)

    def test_archived_clocks_and_digests_are_complete(self):
        rows = dataset("validation", "combined")
        table = RESULTS / "TA04/validation-feedback.csv"
        values = from_table(table, rows)
        self.assertEqual(len(values), 80)
        self.assertEqual(len(summarize(values)), 140)
        replacement = deepcopy(rows)
        replacement[needed()[-1]]["sha256"] = "0"*64
        self.assertRaisesRegex(ValueError, "Unpaired", from_table, table, replacement)
