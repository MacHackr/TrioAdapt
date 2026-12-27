from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from rule_report import compare, keyed, previous, report


class PublishedRules(TestCase):
    def test_existing_or_missing_history_cannot_be_substituted(self):
        row = dict(group="primary", arm="adapt", reference="trio", rule="r", subject="3", seed="4101")
        key = ("rule", "subject", "seed")
        self.assertIn(("r", 3, 4101), keyed([row], key, 1))
        self.assertRaises(ValueError, keyed, [], key, 1)
        self.assertRaises(ValueError, keyed, [row, row], key, 2)
        for k in ("group", "arm", "reference"):
            self.assertRaises(ValueError, keyed, [dict(row, **{k: "other"})], key, 1)

    def test_write_once_and_reproduce_without_replacing(self):
        with TemporaryDirectory() as work:
            folder = Path(work)/"data"
            payload = {"test.csv": b"value\n1\n"}
            compare(folder, payload, True)
            compare(folder, payload, False)
            for write in (False, True):
                self.assertRaises(ValueError, compare, folder, {"test.csv": b"other"}, write)
            self.assertEqual((folder/"test.csv").read_bytes(), payload["test.csv"])
            self.assertRaises(ValueError, report, write=True, output=folder)

    def test_complete_prior_design(self):
        inputs = {}
        cases, groups = previous(inputs)
        self.assertEqual((len(cases), len(groups), len(inputs)), (12960, 162, 2))
        self.assertEqual(sum(r["joint_result"] == "undetermined" for r in groups.values()), 18)
        self.assertTrue(all(r["joint_result"] != "undetermined" for r in groups.values() if r["window"] == "temporary"))
