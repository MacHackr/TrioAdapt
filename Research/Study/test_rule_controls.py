from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from review_bounds import STANDARD
from rule_build import digest
from rule_controls import CONTROLS, certificate, compressed, execute, raw


class ControlReceiptTests(TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.original = self.root/"original"
        self.original.mkdir()
        self.data = {c: c.key.encode() for c in CONTROLS}
        for c, v in self.data.items():
            (self.original/(c.key+".csv.gz")).write_bytes(compressed(v))
        for name, result in (("sources", (self.data, {"source": "a"})), ("verified", ("exe", {"binary": "b"}))):
            block = patch("rule_controls."+name, return_value=result)
            block.start()
            self.addCleanup(block.stop)
        block = patch("rule_controls.verify", side_effect=lambda r, b: digest(r))
        block.start()
        self.addCleanup(block.stop)

    def test_receipt_requires_both_and_can_resume(self):
        with patch("rule_controls.execute", side_effect=lambda _, c, r: self.data[c]) as run:
            self.assertRaises((ValueError, FileNotFoundError), certificate, self.root, False, self.original)
            expected = certificate(self.root, True, self.original)
            self.assertEqual(len(expected[2]["checks"]), 2)
            self.assertEqual(certificate(self.root, False, self.original), expected)
            self.assertEqual(certificate(self.root, True, self.original), expected)
            self.assertEqual(run.call_count, 2)
            self.assertTrue(all(call.args[-1] == STANDARD for call in run.call_args_list))
            with patch("rule_controls.verified", return_value=("exe", {"binary": "different"})):
                self.assertRaises(ValueError, certificate, self.root, False, self.original)

    def test_first_difference_blocks_receipt(self):
        with patch("rule_controls.execute", return_value=b"different"):
            self.assertRaises(ValueError, certificate, self.root, True, self.original)
        self.assertFalse((self.root/"controls/controls.json").exists())

    def test_missing_original_fails_closed(self):
        self.assertRaises(ValueError, raw, self.root, CONTROLS[0])
        self.assertRaises(ValueError, execute, "not-a-program", CONTROLS[0], None)
