import csv
from unittest import TestCase

from analyze import RESULTS
from inference import key
from meal_followup import compile_days, read, verify_counts


class FollowupTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = read("coordination")

    def test_incomplete_or_inconsistent_daily_evidence(self):
        with (RESULTS / "TA07/coordination-choices.csv").open(newline="") as stream:
            row = next(r for r in csv.DictReader(stream) if r["arm"] == "constant")
        case = key(row)
        values = self.data[0][case]
        self.assertEqual(verify_counts(row, case, values), (6, [3] * 6))
        for field, altered in (("sha256", "d" * 64), ("first_change_min", "4320"),
                               ("changed_d1", "2"), ("changed", "17"), ("total_1", "23"),
                               ("assessed_1", "17"), ("opportunities", "16")):
            with self.subTest(field=field):
                self.assertRaises(ValueError, verify_counts, {**row, field: altered}, case, values)

    def test_crossday_exposure_attribution(self):
        rows = list(compile_days("coordination", self.data))
        self.assertEqual(len(rows), 280)
        for row in rows:
            self.assertLessEqual(row["prior_only"], row["earlier"])
            self.assertLessEqual(row["prior_only"] + row["affected"], row["n"])
            if row["arm"] == "combined":
                self.assertEqual(row["any_sensor_worse"], 0)
                self.assertEqual(row["reduced"] + row["earlier"], 0)
        second = next(r for r in rows if r["scenario"] == "pulseDown" and r["policy"] == "fixed"
                      and r["arm"] == "memory" and r["day"] == 2)
        self.assertEqual((second["reduced"], second["earlier"], second["prior_only"]), (3, 7, 4))
        self.assertEqual(second["any_sensor_worse"], 2)
        self.assertAlmostEqual(second["tir_delta"], 23 / (288 * 8) * 100)
