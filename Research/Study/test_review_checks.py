"""Audit TA-23 source authentication, directions, count bounds and immutable publication."""
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from analyze import dataset
from campaign import cases
from review_bounds import archived
from review_checks import alternatives, save


class ReviewCheckTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = dataset("settings", "ablation")

    def test_strict_to_lenient_and_back(self):
        for arm in ("adapt", "ablation"):
            for row in alternatives(arm, self.data):
                self.assertEqual(row["n"], 32)
                self.assertLessEqual(row["complete"], row["count_exact"])
                self.assertLessEqual(row["lower"], row["realized"])
                self.assertLessEqual(row["realized"], row["upper"])
                self.assertEqual(row["identified_days"], row["identified_decisions"] + row["complete"])

    def test_unrelated_settings_tapes_refused(self):
        case = cases("settings", ["adapt"])[0]
        bad = {**self.data, case: {**self.data[case], "stimuli": "0"*64}}
        with self.assertRaisesRegex(ValueError, "Unpaired"):
            alternatives("adapt", bad)

    def test_every_event_is_verified(self):
        case = cases("settings", ["adapt"])[0]
        row = self.data[case]
        for k in ("reviews_up", "reviews_down", "reviews_stable", "reviews_limit", "reviews_inadequate",
                  "reviews_blocked", "edits", "coverage", "plasma_coverage", "d2_tir"):
            with self.subTest(key=k), self.assertRaises(ValueError):
                archived({**row, k: row[k]+1}, case.policy)
        other = replace(case, policy="lenient")
        self.assertIn(other, self.data)

    def test_publication_detects_corruption_and_refuses_overwrite(self):
        with TemporaryDirectory() as work:
            folder = Path(work)
            save("check", dict(groups=[dict(e=2)]), dict(total=2), True, folder)
            save("check", dict(groups=[dict(e=2)]), dict(total=2), False, folder)
            with self.assertRaises(ValueError):
                save("check", dict(groups=[dict(e=3)]), dict(total=3), True, folder)
            (folder/"check-groups.csv").write_bytes(b"broken")
            with self.assertRaises(ValueError):
                save("check", dict(groups=[dict(e=2)]), dict(total=2), False, folder)


if __name__ == "__main__":
    unittest.main()
