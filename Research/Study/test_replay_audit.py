from unittest import TestCase
from unittest.mock import patch

from campaign import cases
from replay_audit import PLANS, predictive_jobs


def known(plan, _):
    return {c: {"sha256": c.key} for c in cases(plan, ("adapt", "ablation", "reversible", "calibrated", "combined"))}


@patch("replay_audit.dataset", known)
class AuditMatrixTests(TestCase):
    def test_counts_and_coverage(self):
        plans = (*PLANS, "transfer", "validation")
        for extra, short, expected in ((False, False, 1952), (True, False, 5720), (True, True, 39)):
            jobs = list(predictive_jobs(plans, extra, short))
            self.assertEqual(len(jobs), expected)
            self.assertTrue(all(c.key == digest for c, digest in jobs))
            self.assertEqual(len(set(c for c, _ in jobs)), expected)
            self.assertEqual(sum(c.policy == "spaced" for c, _ in jobs), 0 if not extra else 9 if short else 840)
            self.assertTrue(all(c.arm not in ("calibrated", "reversible") for c, _ in jobs if c.policy == "spaced"))

    def test_repeated_plan_cannot_inflate_coverage(self):
        with self.assertRaisesRegex(ValueError, "twice"):
            list(predictive_jobs(("primary", "primary"), True, True))
