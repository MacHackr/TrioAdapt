from dataclasses import replace
import gzip
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from campaign import cases
from metrics import Case
from paired_runner import (CELLS, FILES, HEADER, PLANS, component, fetch, manifest, matrix,
                           methods, rows_for)
from sensor_runner import pack
from test_paired_trace import example


class MatchedRunnerTests(TestCase):
    def test_ten_trajectories_for_every_profile_clock(self):
        for stage, counts in [("trio", [320, 160, 80, 80, 80]), ("controllers", [1920, 960, 480, 320, 480])]:
            for plan, wanted in zip(PLANS, counts, strict=True):
                prior = {c: {} for c in cases(plan, methods(plan, stage))}
                with patch("paired_runner.predictions", return_value=prior), patch("paired_runner.original", return_value=prior):
                    units, rows = matrix(plan, stage)
                    self.assertEqual(len(units)*10, wanted)
                    self.assertEqual(len(rows), wanted)
                    self.assertEqual(set(rows), set(prior))
                    prior.pop(units[0])
                    self.assertRaises(KeyError, matrix, plan, stage)
        self.assertRaises(ValueError, methods, "validation", "dynamic")
        self.assertRaises(ValueError, methods, "stress", "controllers")
        self.assertRaises(ValueError, methods, "primary", "experimental")
        self.assertEqual(len(cases("primary", methods("primary", "dynamic"))), 640)

    def test_single_pipeline_and_digests(self):
        examples = [example(*k) for k in CELLS]
        before = {c: s for c, _, s in examples}
        raw = {c: r for c, r, _ in examples}
        sim = Case("regime", 401, 9301, "stable", "fixed")
        observed = rows_for(sim, raw, before)
        self.assertEqual({k:len(v) for k, v in observed.items()}, FILES)
        self.assertEqual(len({r["invariant"] for r in observed["sources"]}), 1)
        self.assertEqual(len({r["warmup"] for r in observed["sources"]}), 1)
        self.assertEqual(observed["forks"][0]["sensor"], 3)
        info = manifest("offset", "controllers", before)
        before[sim] = {**before[sim], "sha256":"8"*64}
        self.assertNotEqual(info, manifest("offset", "controllers", before))
        self.assertRaises(ValueError, rows_for, sim, raw, before)

    def test_recover_one_component_and_direct_original(self):
        packet = pack(HEADER+b"first\n"+HEADER+b"second\n", b"proof")
        self.assertEqual(component(packet, ("a", "b"), "b"), HEADER+b"second\n")
        self.assertRaises(ValueError, component, packet, ("a", "b", "c"), "a")
        self.assertRaises(ValueError, component, packet, ("a", "b"), "c")
        for arm, folder in (("sigmoid", "sigmoid"), ("logarithmic", "dynamic"), ("trio", "confirm")):
            case = Case(arm, 3, 4101, "stable", "fixed")
            with TemporaryDirectory() as name:
                root = Path(name)
                local = root/folder/"traces"
                local.mkdir(parents=True)
                (local/(case.key+".csv.gz")).write_bytes(gzip.compress(b"case"))
                self.assertEqual(fetch("primary", case, root), b"case")
                if arm != "trio":
                    self.assertRaises(ValueError, fetch, "transfer", replace(case, subject=101), root)
