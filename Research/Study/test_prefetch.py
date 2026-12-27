from contextlib import redirect_stdout
from concurrent.futures import ThreadPoolExecutor
import gzip
from io import StringIO
from pathlib import Path
from subprocess import CompletedProcess, TimeoutExpired
from tempfile import TemporaryDirectory
from threading import Barrier
from unittest import TestCase
from unittest.mock import patch

from campaign import cases, run_one
from prefetch import assist, install, long_run, pending, position, prepare, retry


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

    def test_only_wall_time_differs(self):
        executable, case = self.work/"trio-study", self.cases[0]
        data = b"identical-output\n"
        result = CompletedProcess([], 0, stdout=data, stderr=b"")
        with patch("prefetch.subprocess.run", return_value=result) as invoke, \
                patch("prefetch.score", return_value=42) as local, patch("campaign.score", return_value=42) as prior:
            self.assertEqual(run_one(executable, self.folder, case), long_run(executable, self.work, case))
            first, second = invoke.call_args_list
            self.assertEqual(first.args, second.args)
            self.assertEqual(first.kwargs["timeout"], 1200)
            self.assertEqual({**first.kwargs, "timeout": 3600}, second.kwargs)
            local.assert_called_once_with(case, data)
            prior.assert_called_once_with(case, data)
            self.assertEqual(self.path(case).read_bytes(), (self.work/self.path(case).name).read_bytes())
            self.assertRaises(ValueError, long_run, executable, self.work, case)

    def test_extended_timeout_and_partial_output_leave_no_entry(self):
        for error in (TimeoutExpired("test", 3600), CompletedProcess([], 1, b"", b"error"),
                      CompletedProcess([], 0, b"partial", b"")):
            with patch("prefetch.prepare", return_value=self.cases), \
                    patch("prefetch.subprocess.run", side_effect=[error]), \
                    self.assertRaises((TimeoutExpired, RuntimeError, ValueError)):
                assist(self.work, "primary", "logarithmic", 4, 1, extended=True)
            self.assertFalse(list(self.folder.iterdir()))

    def test_independent_locks_and_leads(self):
        planned = cases("primary", ["logarithmic"])
        self.assertEqual(position(8, 0), (8, ""))
        self.assertEqual(position(8, 1), (24, "-1"))
        self.assertEqual(position(8, 2), (40, "-2"))
        self.assertRaises(ValueError, position, 4, 1)
        self.assertRaises(ValueError, position, 8, 3)
        for i in [3, 5, 6, 9, 23, 24, 42, 43]:
            self.path(planned[i]).touch()
        targets = [pending(self.folder, planned, position(8, i)[0]) for i in range(3)]
        self.assertEqual(targets, [planned[12], planned[30], planned[48]])
        self.assertIsNone(pending(self.folder, planned[:48], 40))

    def test_exact_missing_history_only(self):
        first = self.cases[0]
        def finish(binary, directory, case):
            self.assertEqual(case, first)
            self.assertEqual(binary, self.work/"trio-study")
            (directory/self.path(case).name).write_bytes(gzip.compress(b"complete"))
            return {}, False
        with patch("prefetch.prepare", return_value=self.cases), patch("prefetch.long_run", side_effect=finish) as run:
            self.assertRaises(ValueError, retry, self.work, "primary", "logarithmic", "../unplanned")
            self.assertTrue(retry(self.work, "primary", "logarithmic", first.key))
            self.assertFalse(retry(self.work, "primary", "logarithmic", first.key))
            self.assertEqual(run.call_count, 1)
            self.assertEqual(gzip.decompress(self.path(first).read_bytes()), b"complete")
        self.assertEqual(list(self.folder.iterdir()), [self.path(first)])

    def test_no_retry_after_change_of_binary_or_matrix(self):
        with patch("prefetch.prepare", side_effect=[self.cases, self.cases[:-1]]), \
                patch("prefetch.long_run", return_value=({}, False)):
            self.assertRaises(ValueError, retry, self.work, "primary", "logarithmic", self.cases[0].key)
        self.assertFalse(list(self.folder.iterdir()))

    def test_three_simultaneous_workers_keep_the_archived_executable(self):
        planned = cases("primary", ["logarithmic"])[:60]
        gate = Barrier(3, timeout=20)
        def run(binary, output, case):
            self.assertEqual(binary, self.work / "trio-study")
            self.assertNotEqual(output, self.folder)
            gate.wait()
            (output/(case.key + ".csv.gz")).write_bytes(gzip.compress(case.key.encode(), mtime=0))
            return {}, False
        with patch("prefetch.prepare", return_value=planned), patch("prefetch.run_one", side_effect=run), \
                redirect_stdout(StringIO()), ThreadPoolExecutor(max_workers=3) as pool:
            results = [pool.submit(assist, self.work, "primary", "logarithmic", 8, 1, i) for i in range(3)]
            self.assertEqual([r.result() for r in results], [1, 1, 1])
        self.assertEqual(set(self.folder.iterdir()), {self.path(planned[k]) for k in (8, 24, 40)})
        self.assertFalse(any(self.work.glob("*.json")))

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
