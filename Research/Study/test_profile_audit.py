from copy import deepcopy
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from profile_audit import audit, check_tables, read_previous
from profile_records import (ENDPOINTS, RESULTS, conditions, contrasts, counts, load, read, sources,
                             ticks, validate)
from profile_sensitivity import confirm


class Counts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.plan = "primary"
        cls.stage = "controllers"
        cls.data, cls.files = load(cls.plan, cls.stage)
        cls.expected = RESULTS/"TA01/primary-adapt-ablation.csv"
        with cls.expected.open(newline="") as src:
            cls.row = next(csv.DictReader(src))

    def test_scopes(self):
        self.assertEqual(len(self.data), 10*8*4*10)
        self.assertEqual(len(self.files), 4)
        self.assertEqual(len(contrasts("coordination", "trio")), 4)
        self.assertEqual(len(contrasts("validation", "trio")), 5)
        self.assertEqual(len(contrasts("primary", "dynamic")), 2)
        self.assertEqual(len(sources("primary", "dynamic")), 3)
        with self.assertRaises(ValueError):
            contrasts("coordination", "dynamic")
        with self.assertRaises(ValueError):
            contrasts("offset", "controllers")

    def test_sensor_consistency(self):
        original = validate(self.row)
        self.assertEqual(original.edits, 0)
        self.assertEqual(ticks(self.row["tir"], 1728), original.value("tir"))
        for change in (dict(coverage="99"), dict(sha256="000"), dict(d1_tir="11.1234"), dict(d1_tir="0"),
                       dict(tbr70="50"), dict(tbr54="50"), dict(tir="nan"),
                       dict(reviews_down="1"), dict(edits="0.5"), dict(option="none")):
            with self.assertRaises(ValueError, msg=str(change)):
                validate({**self.row, **change})

    def test_complete_pairs(self):
        _, ids, seeds = conditions(self.plan, self.stage)
        array = counts(self.data, "adapt", ids, seeds)
        self.assertEqual(array.shape, (8, 14))
        with TemporaryDirectory() as tmp:
            path = Path(tmp)/"partial.csv"
            with self.expected.open() as src:
                header, first = next(src), next(src)
            for raw in (header+first, header+first*2, header+first.rstrip()+",x\n"):
                path.write_text(raw)
                with self.assertRaises(ValueError):
                    read(path, ("adapt", "ablation"), ids, seeds)

    def test_first_gate(self):
        pair = ("adapt", "ablation")
        result, hashes = audit(self.plan, self.stage, self.data, *pair, RESULTS)
        details = result["conditions"]
        archived, gate, second = read_previous(RESULTS, self.plan, *pair)
        self.assertEqual(second, hashes)
        self.assertEqual(len(result["profiles"]), 8)
        self.assertEqual(result["summary"][0]["point"], 14)
        self.assertEqual(result["summary"][0]["intervals"], 9)
        expected = deepcopy(gate["checks"])
        expected[0]["point_pass"] = False
        with self.assertRaises(ValueError):
            check_tables(details, expected, archived, gate, 32)
        archived[ENDPOINTS[0]]["hi"] = "0"
        with self.assertRaises(ValueError):
            check_tables(details, gate["checks"], archived, gate, 32)

    def test_preserve_outputs(self):
        with TemporaryDirectory() as tmp:
            target = Path(tmp)/"receipt"
            with self.assertRaises(ValueError):
                confirm(target, b"abc", False)
            confirm(target, b"abc", True)
            confirm(target, b"abc", False)
            with self.assertRaises(ValueError):
                confirm(target, b"def", True)
            self.assertEqual(target.read_bytes(), b"abc")
