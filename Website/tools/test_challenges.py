from unittest import TestCase

import challenges as c


class ChallengeTests(TestCase):
    def test_denominators(self):
        for plan in c.AVAILABLE:
            cells = c.group(plan)
            self.assertEqual(len(cells), {"settings":4, "stress":16, "model":6}[plan])
            for cell in cells:
                for value in cell["values"].values():
                    self.assertLessEqual(value["lower"] + value["higher"], 16)

    def test_observed_manual_events_are_sums(self):
        data = c.group("settings")
        for row, counts in zip(data, ((4, 7), (0, 0), (6, 9), (0, 4)), strict=True):
            info = row["values"]["edits"]
            self.assertEqual((info["left"], info["right"]), counts)
        target = data[-1]["values"]["tir"]
        self.assertAlmostEqual(target["left"] - target["right"], -0.123, delta=0.00051)

    def test_rejects_changes_to_either_arm(self):
        for arm, field, wrong in (("adapt", "seed", "7101"), ("trio", "stimuli", "0"*64),
                                  ("trio", "coverage", "80"), ("adapt", "tbr70", "44")):
            pair, table = c.load("settings")
            pair[arm][0][field] = wrong
            with self.assertRaises(ValueError):
                c.collect("settings", pair, table)

    def test_rejects_duplicate_case_and_missing_intervals(self):
        pair, table = c.load("settings")
        with self.assertRaises(ValueError):
            c.collect("settings", pair, table[1:])
        pair["trio"][-1] = dict(pair["trio"][0])
        with self.assertRaises(ValueError):
            c.collect("settings", pair, table)

    def test_rejects_paired_or_direction_mixup(self):
        for key in ("higher", "left", "difference", "n_pairs", "n_subjects"):
            pair, table = c.load("settings")
            table[0][key] = "19"
            with self.assertRaises(ValueError):
                c.collect("settings", pair, table)
