from dataclasses import replace
import gzip
from unittest import TestCase

from fork_runner import table
from pool_check import archive_rows
from pool_runner import (PLANS, compare_inputs, design, expanded, historical, parse_trial, recheck, signature, unique)
from test_pool_check import fixture


class Study(TestCase):
    def test_isolated_design(self):
        already = set()
        for plan in PLANS:
            tasks = design(plan)
            self.assertEqual(len(set(expanded(tasks))), 3*PLANS[plan])
            self.assertFalse(already.intersection(tasks))
            already.update(tasks)
            for x in tasks:
                self.assertIn(replace(x, policy="fixed"), tasks)
                self.assertIn(replace(x, policy="standard"), tasks)
                if plan.startswith("fresh"):
                    self.assertIn(x.seed, range(13101, 13109))
            self.assertTrue(all(c.seed == 101 for c in design("pilot")))
        self.assertEqual(len(already), 980)

    def test_historical_and_stimulus_checks(self):
        history = historical("pilot")
        case = design("pilot")[0]
        self.assertIn(case, history)
        witnesses = {c: dict(history[case]) for c in expanded([case])}
        compare_inputs(case, witnesses, history)
        witnesses[case]["sha256"] = "0"*64
        with self.assertRaises(ValueError):
            compare_inputs(case, witnesses, history)
        witnesses[case]["stimuli"] = "0"*64
        with self.assertRaises(ValueError):
            compare_inputs(case, witnesses, None)
        with self.assertRaises(ValueError):
            signature("pilot", "abc", history)

    def test_reject_incomplete(self):
        case = design("pilot")[0]
        with self.assertRaises(ValueError):
            unique([("pool", 1), ("pool", 1)])
        with self.assertRaises(ValueError):
            parse_trial(case, b"", b'{"equal":[],"pool":[]}', None)

    def test_recompute_all_and_only_requested_arms(self):
        tasks = [replace(fixture()[0], arm="adapt")]
        records = []
        for method in ("pool", "equal"):
            key, _, details = fixture(method)
            records.extend(archive_rows(key, details))
        def compressed(rows):
            return gzip.compress(table(rows), mtime=0)
        self.assertEqual(len(recheck(compressed(records), tasks)), 2)
        for group in (records[:5], records[5:], records[5:]+records[:5], records+records):
            with self.assertRaises(ValueError):
                recheck(compressed(group), tasks)
