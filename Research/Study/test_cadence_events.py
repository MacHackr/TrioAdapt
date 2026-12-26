from dataclasses import replace
import gzip
from hashlib import sha256
from pathlib import Path
import tempfile
from unittest import TestCase

from cadence_events import summarize, trace
from metrics import Case


def example():
    return [dict(plan="cadence", arm="combined", scenario="up", subject=201, seed=9101, first_divergence_h=72,
                 day=d, scheduled=int(d in (2, 4)), actionable_skip=int(d in (3, 5)), direction="up",
                 actual="none" if d % 2 else "stable", inspection="up" if d in (3, 5) else "stable",
                 daily_review="up" if d == 3 else "stable",
                 next_tir=25 + d, next_tbr70=1, next_tbr54=0, next_rescues=int(d == 5)) for d in range(1, 6)]


class EventTests(TestCase):
    def test_conditional_denominators_and_first_change(self):
        rows = example()
        summary = summarize(rows)[0]
        self.assertEqual(summary["cases_diverged"], 1)
        self.assertEqual(summary["first_72h"], 1)
        self.assertEqual(summary["omitted_actionable"], 2)
        self.assertEqual(summary["daily_edits"], 1)
        self.assertEqual(summary["after_actionable_tir"], 29)
        self.assertEqual(summary["after_actionable_rescues"], .5)
        self.assertIsNone(summary["after_blocked_tir"])
        self.assertRaises(ValueError, summarize, rows[1:])
        rows[-1]["first_divergence_h"] = None
        self.assertRaises(ValueError, summarize, rows)

    def test_classification_separates_blocked_and_actionable(self):
        rows = example()
        rows[-1].update(inspection="blocked", actionable_skip=0)
        summary = summarize(rows)[0]
        self.assertEqual(summary["omitted_blocked"], 1)
        self.assertEqual(summary["omitted_actionable"], 1)
        self.assertEqual(summary["after_blocked_rescues"], 1)
        self.assertEqual(summary["after_actionable_rescues"], 0)

    def test_cache_integrity_checked_before_parsing(self):
        case = Case("combined", 201, 9101, "down", "spaced")
        expected = {"sha256": sha256(b"ref").hexdigest()}
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work) / "cadence" / "traces"
            folder.mkdir(parents=True)
            (folder / (case.key + ".csv.gz")).write_bytes(gzip.compress(b"not the confirmed data"))
            self.assertRaisesRegex(ValueError, "match", trace, Path(work), "cadence", case, expected)
            self.assertRaisesRegex(ValueError, "schedule", trace, Path(work), "cadence",
                                   replace(case, policy="fixed"), expected)
