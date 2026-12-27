from dataclasses import replace
from unittest import TestCase
from unittest.mock import patch

from analyze import MEAL_ARMS, compare, dataset, meal_dataset
from campaign import cases
from prefix_series import blocks


class ComparisonTests(TestCase):
    def test_reserved_identifiers(self):
        names = cases("coordination", (*MEAL_ARMS, "trio"))
        self.assertEqual(len(set(names)), 400)
        self.assertEqual({c.subject for c in names}, set(range(301, 309)))
        self.assertEqual({c.seed for c in names}, {9201})
        self.assertEqual(len(blocks("coordination")), 8)
        self.assertRaises(ValueError, meal_dataset, "coordination", "adapt", "trio")
        self.assertRaises(ValueError, meal_dataset, "settings", "memory", "combined")

    def test_tied_endpoints_still_require_fewer_edits(self):
        # Use the previously studied development-independent TA-04 table as a mock.
        # No reserved profiles, test seeds, synthetic trajectories or outcomes are generated here.
        old = dataset("validation", "combined")
        saved = {c: old[c] for c in cases("validation", ["combined"])}
        fixture = {replace(c, arm=a): dict(r) for c, r in saved.items() for a in MEAL_ARMS}
        _, report = compare("validation", fixture, "memory", "combined")
        self.assertEqual(len(report["gate"]["checks"]), 14)
        self.assertEqual(sum(r["point_pass"] for r in report["gate"]["checks"]), 12)
        self.assertEqual(len(report["warnings"]), 12)
        self.assertEqual(sum(r["warning"] for r in report["warnings"]), 0)
        first = cases("validation", ["memory"])[0]
        fixture[first]["rescues"] += 1
        _, report = compare("validation", fixture, "memory", "combined")
        self.assertEqual(sum(r["warning"] for r in report["warnings"]), 1)
        self.assertEqual(sum(r["point_pass"] for r in report["gate"]["checks"]), 12)

    def test_frozen_controllers_cannot_change(self):
        old = dataset("validation", "combined")
        archived = {c: old[c] for c in cases("validation", ["combined"])}
        fixture = {replace(c, arm=a): dict(r) for c, r in archived.items() for a in MEAL_ARMS}
        with patch("analyze.load", return_value=fixture), patch("analyze.dataset", return_value=old):
            self.assertEqual(len(meal_dataset("validation", "memory", "constant")), 320)
            first = cases("validation", ["combined"])[0]
            fixture[first]["sha256"] = "0"*64
            self.assertRaises(ValueError, meal_dataset, "validation", "memory", "current")
