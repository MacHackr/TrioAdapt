"""Cross-check the displayed sums in the two published profile choice tables."""
from unittest import TestCase

import assignments
from files import RESULTS, rows


def signed(n):
    return str(n).replace("-", "−")


class ProfileTextTests(TestCase):
    def test_tables_include_change_criteria_as_well_as_time(self):
        root = RESULTS / "TA26"
        lines = (root / "README.md").read_text(encoding="utf-8").splitlines()
        published = [line for line in lines if line.startswith(("| Je Profil,", "| Einheitlich,"))]
        expected = []
        for plan in ("primary", "transfer"):
            folds = rows(root / (plan + "-folds.csv"))
            variation = rows(root / (plan + "-variation.csv"))
            table = assignments.group(plan)["held"]
            for rule in assignments.RULES:
                with self.subTest(plan=plan, rule=rule):
                    name = "Je Profil" if rule.startswith("profile") else "Einheitlich"
                    option = "Original erlaubt" if rule.endswith("trio") else "sieben Lernverfahren"
                    selected = [r for r in variation if r["rule"] == rule]
                    self.assertEqual(len(selected), 8)
                    changes = sum(r["changed"] == "True" for r in selected)
                    overall, = [r for r in folds if r["rule"] == rule and r["held"] == "all"]
                    times, up, down = table[rule]
                    total = int(overall["passed_times"]) + int(overall["passed_edits"])
                    self.assertEqual(total, times + (up < 0) + (down < 0))
                    expected.append(f"| {name}, {option} | {changes} von 8 | {times}/12 | "
                                    f"{signed(up)} / {signed(down)} | {total}/14 |")
        self.assertEqual(len(expected), 8)
        self.assertListEqual(published, expected)
