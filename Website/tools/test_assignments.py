from unittest import TestCase

import assignments as a
from files import RESULTS, rows


class AssignmentTests(TestCase):
    def records(self, tag):
        return rows(RESULTS / "TA26" / ("primary-" + tag + ".csv"))

    def test_complete_portfolio(self):
        for plan in a.AVAILABLE:
            data = a.group(plan)
            self.assertEqual(sum(r["draws"] for r in data["counts"]), 8**8)
            self.assertEqual(data["counts"][-1]["draws"], 7**8)
            self.assertEqual(len(data["held"]), 4)
            self.assertEqual(len(data["bounds"]), 4)

    def test_main_group_matches_two_independent_calculations(self):
        data = a.group("primary")
        self.assertEqual([sum(row[key] for row in data["counts"]) for key in a.COLUMNS],
                         [16777216, 262472, 13107200, 224167, 160, 33536, 61840, 0, 0])
        self.assertEqual(data["counts"][-1]["sensor"], 0)
        self.assertEqual(sum(data["bounds"]["down-fixed"]), -365)
        self.assertEqual(sum(data["bounds"]["down-standard"]), -45)
        self.assertEqual(data["held"]["profile_or_trio"], [12, 0, -4])

    def test_one_missing_case_and_two_inconsistent_intersections(self):
        for idx, key, wrong in ((4, "draws", "168069"), (6, "main", "151222"),
                                (6, "main_model", "99779"), (0, "sensor", "0")):
            table = self.records("counts")
            table[idx][key] = wrong
            with self.assertRaises(ValueError):
                a.counts(table)

    def test_lost_minutes_or_units(self):
        for idx, key, wrong in ((0, "003", "89"), (0, "unit", "edits"), (6, "feasible", "True")):
            table = self.records("limits")
            table[idx][key] = wrong
            with self.assertRaises(ValueError):
                a.bounds(table, range(3, 11))

    def test_held_out_is_a_sum_before_classification(self):
        for idx, key, wrong in ((1, "pairs", "32"), (0, "down_standard_edits", "1"),
                                (4, "passed_times", "11"), (4, "main", "True")):
            table = self.records("folds")
            table[idx][key] = wrong
            with self.assertRaises(ValueError):
                a.held(table, (4101, 4102, 4103, 4104))
