"""Controls for the TA-03 execution amendment, independent of a release binary."""
from pathlib import Path
import gzip
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from prefix import sha
from prefix_series import paths
from transfer_direct import CONTROL, FOLLOWUP
from transfer_prefix import approved, executable
from transfer_series import additional_controls, blocks, consecutive, setup


class TransferPrefixTests(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = root = Path(temp.name)
        self.product = root / "transfer-prefix"
        self.product.mkdir()
        (self.product / "trio-study").write_bytes(b"fixture")
        self.key = sha(b"fixture")
        self.groups = blocks()
        self.files = setup(root, self.key, "controls")

    def test_orders(self):
        self.assertEqual(len(self.groups), 16)
        self.assertEqual(self.groups[0], list(CONTROL))
        self.assertEqual(self.groups[7][0], FOLLOWUP[0])
        self.assertEqual(self.groups[14][3], FOLLOWUP[1])
        self.assertTrue(all(c.arm == "trio" for group in self.groups for c in group))

    def test_abort_early(self):
        for i in [0, 2, 3]:
            paths(self.groups[i], *self.files[1:])[-1].touch()
        self.assertRaises(ValueError, consecutive, self.groups, self.files, False)
        paths(self.groups[1], *self.files[1:])[-1].touch()
        self.assertEqual(consecutive(self.groups, self.files, False), self.groups[:4])
        self.assertRaises(ValueError, consecutive, self.groups, self.files, True)
        for group in self.groups[4:]:
            paths(group, *self.files[1:])[-1].touch()
        self.assertEqual(consecutive(self.groups, self.files, True), self.groups)

    def test_changed_provenance(self):
        self.assertRaises(ValueError, executable, self.product)
        self.assertRaises(ValueError, setup, self.root, self.key, "different")
        (self.root / "transfer-reference" / "series.json").unlink()
        self.assertRaises(ValueError, setup, self.root, self.key, "controls")

    @patch("transfer_prefix.combined_controls")
    def test_missing_or_changed_receipt(self, combined):
        combined.return_value = {"fixture": True}
        self.assertRaises(FileNotFoundError, approved, self.root, self.root)
        (self.root / "prefix-controls.json").write_bytes(b"wrong")
        self.assertRaises(ValueError, approved, self.root, self.root)

    @patch("transfer_series.controls")
    def test_late_comparison_covers_every_byte(self, control):
        raw = [c.key.encode() for c in FOLLOWUP]
        control.return_value = raw
        traces = self.files[1]
        for c, data in zip(FOLLOWUP, raw, strict=True):
            path = traces / (c.key + ".csv.gz")
            path.write_bytes(gzip.compress(data))
        audit = additional_controls(self.root, traces)
        control.assert_called_once_with(self.root, followup=True)
        self.assertEqual([x["sha256"] for x in audit], list(map(sha, raw)))
        path.write_bytes(gzip.compress(data + b"\n"))
        self.assertRaises(ValueError, additional_controls, self.root, traces)
