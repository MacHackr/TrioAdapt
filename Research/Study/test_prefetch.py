from contextlib import redirect_stdout
import gzip
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from campaign import cases
from prefetch import assist, install, pending, prepare


class PrefetchTests(TestCase):
    def setUp(self):
        work = TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.work = Path(work.name)
        self.folder = self.work / "traces"
        self.folder.mkdir()
        self.cases = cases("primary", ["logarithmic"])[:8]

    def path(self, case):
        return self.folder / (case.key + ".csv.gz")

    def test_leave_a_runway_skip_finished_cases_and_stop_at_end(self):
        self.assertRaises(ValueError, pending, self.folder, self.cases, 3)
        self.assertEqual(pending(self.folder, self.cases, 4), self.cases[4])
        for i in [3, 5, 6]:
            self.path(self.cases[i]).touch()
        self.assertEqual(pending(self.folder, self.cases, 4), self.cases[7])
        self.assertIsNone(pending(self.folder, self.cases, 5))

    def test_no_overwriting_on_race_or_difference(self):
        src, dst = self.work / "src", self.work / "dst"
        first = gzip.compress(b"one", mtime=0)
        src.write_bytes(first)
        self.assertTrue(install(src, dst))
        src.unlink()  # original temporary file is gone, released link remains
        src.write_bytes(gzip.compress(b"one", mtime=1))
        self.assertFalse(install(src, dst))
        src.write_bytes(gzip.compress(b"two", mtime=0))
        self.assertRaises(ValueError, install, src, dst)
        self.assertEqual(dst.read_bytes(), first)

    def test_reject_batch_and_changed_design(self):
        self.assertRaises(ValueError, prepare, self.work, "primary", "sigmoid")
        self.assertRaises(ValueError, prepare, self.work, "coordination", "trio")
        self.assertRaises(ValueError, prepare, self.work, "stress", "logarithmic")
        with patch("prefetch.prepare", side_effect=[self.cases, self.cases[:-1]]), \
                patch("prefetch.run_one", return_value=({}, False)):
            self.assertRaises(ValueError, assist, self.work, "primary", "logarithmic", 4, 1)
        self.assertFalse(list(self.folder.iterdir()))

    def test_unchanged_master_campaign(self):
        def run(binary, output, case):
            self.assertEqual(binary, self.work / "trio-study")
            self.assertNotEqual(output, self.folder)
            path = output / (case.key + ".csv.gz")
            path.write_bytes(gzip.compress(case.key.encode(), mtime=0))
            return {}, False
        master = self.work / "primary-logarithmic.json"
        master.write_text("before")
        with patch("prefetch.prepare", return_value=self.cases), patch("prefetch.run_one", side_effect=run), \
                redirect_stdout(StringIO()):
            self.assertEqual(assist(self.work, "primary", "logarithmic", 4, 2), 2)
            self.assertEqual(assist(self.work, "primary", "logarithmic", 4, None), 2)
            self.assertEqual(assist(self.work, "primary", "logarithmic", 4, None), 0)
        self.assertEqual(master.read_text(), "before")
        self.assertEqual(set(self.folder.iterdir()), {self.path(c) for c in self.cases[4:]})
