"""Verify plan separation and rejection of partial tables without opening any held-out result."""
import csv
from dataclasses import replace
from pathlib import Path
import tempfile
from unittest import TestCase

from analyze import RESULTS, FORECAST_ARMS, dataset
from campaign import CADENCE, cases, write_summary
from inference import check_row


class SupplementTests(TestCase):
    def test_schedules_pair_across_identical_keys(self):
        for plan, n in [("cadence", 40), ("cadence-primary", 160), ("cadence-transfer", 80)]:
            sparse = cases(plan, ["combined"])
            dense = cases(CADENCE[plan], ["combined"])
            self.assertEqual(len(sparse), n)
            self.assertEqual(len(dense), 2*n)
            self.assertEqual({replace(c, policy=p) for c in sparse for p in ("fixed", "standard")}, set(dense))
            self.assertTrue(all(c.policy == "spaced" for c in sparse))
        validation = cases("validation", ["combined"])
        self.assertEqual({c.subject for c in validation}, set(range(201, 209)))
        self.assertEqual({c.seed for c in validation}, {9101})
        self.assertTrue({c.subject for c in cases("development", FORECAST_ARMS)}.isdisjoint(
            {c.subject for c in validation}))

    def test_count_contract(self):
        with (RESULTS / "Pilot/selected.csv").open(newline="") as stream:
            row = next(csv.DictReader(stream))
        self.assertRaises(ValueError, check_row, {**row, "policy": "spaced"})
        spaced = {**row, "policy": "spaced", "reviews_stable": "2"}
        check_row(spaced)
        for field in ("reviews_blocked", "reviews_limit"):
            self.assertRaises(ValueError, check_row, {**spaced, field: "1", "reviews_stable": "1"})
        self.assertRaises(ValueError, check_row, {**row, "policy": "invalid"})

    def test_segregated_results(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work) / "TA04"
            folder.mkdir()
            # Deliberately empty files stand in for ongoing runs, never substituted by the analysis.
            (folder / "validation-adapt-ablation.partial.csv").write_text("")
            self.assertRaises(FileNotFoundError, dataset, "validation", "trio", Path(work), "combined")
            with (RESULTS / "Pilot/selected.csv").open(newline="") as stream:
                row = next(csv.DictReader(stream))
            write_summary(folder / "validation-adapt-ablation.csv", [row])
            self.assertRaises(ValueError, dataset, "validation", "trio", Path(work), "combined")
