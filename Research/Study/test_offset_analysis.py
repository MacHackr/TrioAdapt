from dataclasses import asdict, replace
from unittest import TestCase

from metrics import Case, LENGTH
from offset_analysis import verify_reference, verify_row
from offset_original import SPOTS, blocks
from offset_check import grid


class OffsetArchiveTests(TestCase):
    def test_recorded_control_values(self):
        c = Case("regime", 401, 9301, "down", "fixed")
        source = dict(sha256="b"*64, stimuli="a"*64)
        base = dict(**asdict(c), **source, initial="c"*64, review_prefix="d"*64, steady=1.2,
                    starting=grid(1.2, 9301)[10]["hourly"], reductions=0, error="2e-15")
        self.assertEqual(verify_row(c, base, source, 1.2), 2e-15)
        for k, v in (("error", "nan"), ("error", "2e-8"), ("stimuli", "e"*64), ("starting", .1),
                     ("reductions", 1), ("steady", 1.3), ("initial", ""), ("seed", 9302)):
            self.assertRaises(ValueError, verify_row, c, {**base, k: v}, source, 1.2)
        previous = replace(c, arm="memory")
        verify_row(previous, dict(base, arm="memory", error="", reductions=18), source, 1.2)
        self.assertRaises(ValueError, verify_row, previous, dict(base, arm="memory"), source, 1.2)

    def test_reference_evidence_bound_to_groups(self):
        digest, revision = "f"*64, "a"*40
        receipts = [dict(arm="trio", subject=s, seed=k, traces=[digest]*10, calls=LENGTH, saved=9*LENGTH)
                    for s, k in ((3, 4101), (201, 9101))]
        accepted = dict(binary_sha256=digest, original_sources=73, tz="Europe/Berlin",
                        revision=revision, controls=receipts)
        values = {c: dict(sha256=f"{i:064x}") for i, c in enumerate(c for group in blocks() for c in group)}
        batches = [dict(arm="trio", subject=g[0].subject, seed=g[0].seed, calls=LENGTH, saved=9*LENGTH,
                        steps_by_width=[LENGTH]+[0]*9, traces=[values[c]["sha256"] for c in g],
                        evidence_sha256=digest) for g in blocks()]
        spots = [dict(case=c.key, sha256=values[c]["sha256"], bytes_compared=20000) for c in SPOTS]
        report = dict(binary_sha256=digest, revision=revision, batches=batches, followup=spots, calls=8*LENGTH,
                      saved=72*LENGTH, total=80*LENGTH)
        verify_reference(report, accepted, values, digest)
        for k, v in (("followup", spots[:1]), ("revision", "HEAD"), ("calls", 1), ("batches", batches[::-1]),
                     ("batches", [dict(batches[0], saved=0), *batches[1:]])):
            self.assertRaises(ValueError, verify_reference, {**report, k: v}, accepted, values, digest)
        self.assertRaises(ValueError, verify_reference, report, dict(accepted, original_sources=72), values, digest)
        self.assertRaises(ValueError, verify_reference, report, accepted, values, "a"*64)
