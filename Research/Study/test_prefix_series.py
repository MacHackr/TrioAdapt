from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from prefix import sha
from prefix_series import approved, blocks, measure, paths, prepare, profiles


class PrefixSeriesTests(TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.product, self.cache = self.root/"release", self.root/"output"
        self.product.mkdir()
        (self.product/"trio-study").write_bytes(b"fixture")
        self.key = sha(b"fixture")
        self.planned = blocks("primary")
        self.files = prepare(self.cache, self.product, "primary", self.planned, self.key, "controls")
        self.group = self.planned[0]
        self.peers = {replace(c, arm="combined"): {"stimuli": c.scenario} for c in self.group}
        self.rows = [{"stimuli": c.scenario} for c in self.group]
        self.raw = [c.key.encode() for c in self.group]

    def test_incomplete_profiles(self):
        self.assertEqual(len(self.planned), 32)
        for group in self.planned[:3]+self.planned[4:8]:
            paths(group, *self.files[1:])[-1].write_bytes(b"fixture")
        self.assertEqual(list(profiles(self.planned, self.files)), [])
        paths(self.planned[3], *self.files[1:])[-1].write_bytes(b"fixture")
        self.assertEqual([x for x, _ in profiles(self.planned, self.files)], [3, 4])
        self.assertRaises(ValueError, prepare, self.cache, self.product, "primary", self.planned, self.key, "changed")

    @patch("prefix_series.collect")
    def test_no_incomplete_controls(self, collect):
        collect.return_value = {"binary_sha256": self.key, "controls": [{}]*2}
        self.assertRaises(ValueError, approved, "primary", self.product, self.root, self.cache)

    @patch("prefix_series.audit")
    @patch("prefix_series.execute")
    def test_commit_and_read(self, execute, audit):
        execute.return_value = self.raw, b"evidence"
        audit.return_value = self.rows, {"calls": 321}
        self.assertFalse(measure(self.group, self.files, self.peers)[2])
        self.assertTrue(measure(self.group, self.files, self.peers, True)[2])
        execute.assert_called_once()
        audit.assert_called_with(self.group, self.raw, b"evidence")
        audit.return_value = self.rows, {"calls": 322}
        self.assertRaises(ValueError, measure, self.group, self.files, self.peers, True)

    @patch("prefix_series.audit")
    @patch("prefix_series.execute")
    def test_unpaired_batch_remains_invisible(self, execute, audit):
        execute.return_value = self.raw, b"evidence"
        self.rows[-1]["stimuli"] = "bad"
        audit.return_value = self.rows, {"calls": 123}
        self.assertRaises(ValueError, measure, self.group, self.files, self.peers)
        outputs, receipt, marker = paths(self.group, *self.files[1:])
        self.assertFalse(any(x.exists() for x in outputs+[receipt, marker]))
        self.assertRaises(FileNotFoundError, measure, self.group, self.files, self.peers, True)
