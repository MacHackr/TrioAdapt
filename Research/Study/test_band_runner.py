from dataclasses import replace
import gzip
from unittest import TestCase

from band_check import TAPE, checked, replay, tables
from band_runner import PLANS, compare_inputs, design, expanded, historical, parse_trial, recheck, signature, unique
from fork_runner import table
from test_band_check import fixture


class Study(TestCase):
    def test_isolated_design(self):
        already = set()
        for plan in PLANS:
            tasks = design(plan)
            self.assertEqual(len(set(expanded(tasks))), 3*PLANS[plan])
            self.assertFalse(already.intersection(tasks))
            already.update(tasks)
            task_set = set(tasks)
            for x in tasks:
                self.assertIn(replace(x, policy="fixed"), task_set)
                self.assertEqual(replace(x, policy="standard") in task_set, plan != "stress")
                if plan.startswith("fresh"):
                    self.assertIn(x.seed, range(14101, 14109))
            self.assertTrue(all(c.seed == 101 for c in design("pilot")))
        self.assertEqual(len(already), 1236)

    def test_historical_and_stimulus_checks(self):
        for plan in ("pilot", "primary", "transfer", "stress"):
            old = historical(plan)
            self.assertTrue(set(design(plan)).issubset(old))
            case = design(plan)[0]
            witnesses = {c: dict(old[case]) for c in expanded([case])}
            compare_inputs(case, witnesses, old)
            witnesses[case]["sha256"] = "0"*64
            with self.assertRaises(ValueError):
                compare_inputs(case, witnesses, old)
            witnesses[case]["stimuli"] = "0"*64
            with self.assertRaises(ValueError):
                compare_inputs(case, witnesses, None)
        with self.assertRaises(ValueError):
            signature("pilot", "abc", historical("pilot"))

    def test_reject_incomplete(self):
        case = design("pilot")[0]
        with self.assertRaises(ValueError):
            unique([("onlineBand", 1), ("onlineBand", 1)])
        with self.assertRaises(ValueError):
            parse_trial(case, b"", b'{"onlineBand":[],"staticBand":[]}', None)

    def test_archive_reconstruction_and_clock(self):
        task, rows, proof = fixture()
        record, tape = checked(task, rows, proof)
        expected = [replace(task, arm="adapt")]
        fixed = replace(task, arm="staticBand")
        f = dict(forecast=replay(fixed.arm, tape), choices=record["choices"])
        a, b = tables(task, record)
        c, d = tables(fixed, f)
        report = table([a, c])
        raw = gzip.compress(tape+tape, mtime=0)
        self.assertEqual(recheck(expected, report, raw), ([a, c], b+d))
        for bad in (table([c, a]), table([a]), table([a, c, c])):
            with self.assertRaises(ValueError):
                recheck(expected, bad, raw)
        for bad in (tape, tape+tape[2:], tape+tape+bytes(TAPE.size)):
            with self.assertRaises(ValueError):
                recheck(expected, report, gzip.compress(bad, mtime=0))
