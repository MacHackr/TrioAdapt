"""TA-01 experiment lock. Never read or alter any evaluation trials here."""
import csv
from pathlib import Path
import shutil
import tempfile
import unittest

from freeze import RESULTS, SWIFT, audit, swift


class FreezeTests(unittest.TestCase):
    def test_locked_selection(self):
        self.assertEqual(swift(audit(RESULTS)), SWIFT.read_text())

    def test_invalid_finals(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work) / "selection"
            shutil.copytree(RESULTS, folder)
            final = folder / "stage2.csv"
            with final.open() as src:
                rows = list(csv.reader(src))
            # Swap top two, cut a finalist, and substitute a duplicate.
            for changed in ([rows[0], rows[2], rows[1], *rows[3:]], rows[:-1], [*rows[:-1], rows[1]]):
                with final.open("w") as out:
                    csv.writer(out).writerows(changed)
                with self.assertRaises(ValueError):
                    audit(folder)


if __name__ == "__main__":
    unittest.main()
