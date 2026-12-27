"""Cross-direction fixtures with known overlap, multiple starts and zero-edit reference worlds."""
import unittest

from joint_cases import Observation, SCENARIOS
from joint_tables import directions, event, strata, subjects, tables
from metrics import Case
from test_joint_cases import fixture, result


def collection(values):
    return {k: Observation(*k, "up", "same", r) for k, r in values.items()}


def worlds(units):
    return {Case(c.arm, i, seed, s, c.policy): dict(row, false_shift=0, return_h=24)
            for i, seed in units for s in SCENARIOS for c, row in fixture().items()}


class JointTables(unittest.TestCase):
    def test_strict_seeds_are_not_a_profile_mean(self):
        data = collection({(1, 1): result(fixed_tir=-5), (1, 2): result(1, 1, fixed_tir=10),
                           (2, 1): result(0, 0), (2, 2): result(1, 0)})
        people, counts, _ = event(data, [1, 2])
        self.assertEqual(len(people), 2)
        self.assertEqual((counts["both_zero"], counts["same_positive"], counts["more"]), (1, 1, 1))
        self.assertEqual((counts["reference_active"], counts["reverse_cases"]), (2, 1))
        self.assertEqual((counts["fewer_met"], counts["fewer_missed"]), (0, 1))
        self.assertEqual((counts["mean_profiles"], counts["all_profiles"]), (1, 0))
        self.assertEqual(counts["goal"], 0)

    def test_both_directions_require_the_exact_same_seed(self):
        left = collection({(1, 1): result(), (1, 2): result(0, 0), (2, 1): result(), (2, 2): result()})
        right = collection({(1, 1): result(0, 0), (1, 2): result(), (2, 1): result(), (2, 2): result()})
        a, b = [event(x, [1, 2])[2] for x in (left, right)]
        detail = directions(a, b)
        self.assertEqual((detail["n"], detail["profiles"], detail["cohort"]), (4, 2, 1))
        self.assertEqual((detail["up_and_down"], detail["up_only"], detail["down_only"]), (2, 1, 1))
        self.assertEqual((detail["mean_profiles"], detail["all_profiles"]), (2, 1))
        self.assertEqual(detail["reference_active_both"], 2)
        b[0].pop((2, 2))
        self.assertRaises(ValueError, directions, a, b)

    def test_offset_starts_are_two_exposures_of_one_profile(self):
        units = [(i, s) for i in [401, 402] for s in (9301, 9302)]
        data = tables("offset", units, worlds(units), [("a", "b")])
        self.assertEqual({k:len(v) for k,v in data.items()}, dict(cases=20, profiles=30, summary=15, directions=6))
        for row in data["summary"]:
            self.assertEqual(row["profiles"], 2)
            self.assertEqual(row["n"], 4 if row["group"] == "offset" else 2)
            self.assertEqual(row["signal_and_goal"], row["n"])

    def test_missing_world_duplicate_pair_or_extra_seed_rejected(self):
        units = [(1, 1), (2, 1)]
        data = worlds(units)
        self.assertRaises(ValueError, subjects, [*units, (2, 2)])
        self.assertRaises(ValueError, subjects, [*units, (1, 1)])
        self.assertRaises(ValueError, tables, "primary", units, data, [("a", "b"), ("a", "b")])
        self.assertRaises(ValueError, list, strata("offset", [(401, s) for s in (9300, 9301, 9302)]))
        data.pop(Case("a", 1, 1, "stable", "standard"))
        self.assertRaises(KeyError, tables, "primary", units, data, [("a", "b")])


if __name__ == "__main__":
    unittest.main()
