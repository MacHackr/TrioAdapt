import tempfile
from pathlib import Path
from unittest import TestCase

from joint_analysis import store


class OutputChecks(TestCase):
    def test_existing_reports_are_immutable(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)/"group"
            data = {"one":b"same", "two":b"same"}
            with self.assertRaises(ValueError):
                store(folder, data, False)
            self.assertFalse(folder.exists())
            store(folder, data, True)
            store(folder, data, False)
            new = {"three":b"absent", "one":b"different"}
            with self.assertRaises(ValueError):
                store(folder, new, True)
            self.assertEqual((folder/"one").read_bytes(), b"same")
            self.assertFalse((folder/"three").exists())
