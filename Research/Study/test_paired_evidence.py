from copy import deepcopy
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from fork_runner import table
from metrics import Case
from paired_evidence import evidence, interventions, read, value, verify
from paired_runner import CELLS, manifest, rows_for
from prefix import sha
from prefix_series import encode
from test_paired_trace import example


def sample_group():
    examples = [example(*k) for k in CELLS]
    before = {c: s for c, _, s in examples}
    raw = {c: r for c, r, _ in examples}
    c = Case("regime", 401, 9301, "stable", "fixed")
    return c, before, rows_for(c, raw, before)


class PairedEvidenceChecks(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c, cls.before, cls.group = sample_group()

    def test_round_trip_manifest_and_rows(self):
        plan, stage = "offset", "controllers"
        c, data, group = self.c, self.before, self.group
        verify(c, group, data)
        with TemporaryDirectory() as name, patch("paired_evidence.matrix", return_value=([c], data)):
            path = Path(name)
            receipt = manifest(plan, stage, data)
            receipt.update(rows={k:len(v) for k, v in group.items()}, outputs={})
            for k, rows in group.items():
                stem = f"offset-controllers-{k}.csv"
                content = table(rows)
                receipt["outputs"][stem] = sha(content)
                (path/stem).write_bytes(content)
                self.assertEqual(read(path/stem), rows)
            blob = encode(receipt)
            (path/"offset-controllers.json").write_bytes(blob)
            worlds, digest = evidence(plan, stage, path)
            self.assertEqual(worlds, {c:group})
            self.assertEqual(digest, sha(blob))
            receipt["histories"] -= 1
            (path/"offset-controllers.json").write_bytes(encode(receipt))
            self.assertRaises(ValueError, evidence, plan, stage, path)
            (path/"offset-controllers.json").write_bytes(blob)
            (path/stem).write_bytes(content[:-5])
            self.assertRaises(ValueError, evidence, plan, stage, path)

    def test_time_order_outcome_clock_and_endpoint(self):
        for name, changes in (
            ("forks", {"decision":2}),
            ("forks", {"factor":4}),
            ("sources", {"sha256":"d"*64}),
            ("sources", {"warmup":"a"*64}),
            ("reviews", {"daily_plasma_below70":1}),
            ("reviews", {"next_day":3, "next_direction":"down"}),
            ("reviews", {"different_end":1}),
            ("reviews", {"first":"up"}),
            ("distances", {"last_miss":72}),
            ("distances", {"by24":0}),
            ("distances", {"restricted":1}),
            ("distances", {"absolute":.5}),
            ("blocks", {"end":70}),
            ("blocks", {"stable_plasma_inside":69}),
            ("factors", {"prior_response":73}),
            ("factors", {"twin_return":72})
        ):
            with self.subTest(table=name, change=changes):
                changed = deepcopy(self.group)
                changed[name][0].update(changes)
                self.assertRaises(ValueError, verify, self.c, changed, self.before)
        for name in self.group:
            changed = deepcopy(self.group)
            changed[name].pop()
            self.assertRaises(ValueError, verify, self.c, changed, self.before)
        self.assertRaises(ValueError, verify, replace(self.c, seed=9302), self.group, self.before)

    def test_five_dates_rebuilt_from_daily_counts(self):
        daily = self.before[replace(self.c, policy="standard")].copy()
        daily.update(d1_tir=50, d2_tir=50, d3_tir=50, d3_tbr70=12.5, d5_tir=50,
                     reviews_up=2, reviews_down=1, edits=3)
        self.assertEqual(interventions(daily), [(1, "up"), (3, "down"), (5, "up")])
        self.assertRaises(ValueError, interventions, dict(daily, d1_tir=100))
        self.assertRaises(ValueError, interventions, dict(daily, d1_tbr70=100))

    def test_damaged_headers_and_nonfinite_data(self):
        for k, text in (("subject", None), ("invariant","123"), ("difference","nan"),
                        ("cgm_absolute","inf"), ("scenario_count","1.0")):
            self.assertRaises(ValueError, value, k, text)
        with TemporaryDirectory() as name:
            path = Path(name)/"rows"
            path.write_text("scenario,scenario\nup,down\n")
            self.assertRaises(ValueError, read, path)
