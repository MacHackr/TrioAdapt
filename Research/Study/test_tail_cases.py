from concurrent.futures import ThreadPoolExecutor
from contextlib import redirect_stdout
import gzip
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Barrier
from unittest import TestCase
from unittest.mock import patch

from campaign import cases
from tail_cases import assist_tail


class TailCaseTests(TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.work = Path(temp.name)
        self.folder = self.work / "traces"
        self.folder.mkdir()
        self.matrix = cases("primary", ["logarithmic"])[:10]
        for module in ("prefetch", "tail_cases"):
            setup = patch(module + ".prepare", return_value=self.matrix)
            setup.start()
            self.addCleanup(setup.stop)

    def file(self, k):
        return self.folder / (self.matrix[k].key + ".csv.gz")

    def test_reverse_skip_and_keep_runway(self):
        observed = []
        def run(binary, directory, case):
            observed.append(case)
            self.assertEqual(binary, self.work/"trio-study")
            self.assertNotEqual(directory, self.folder)
            (directory/(case.key + ".csv.gz")).write_bytes(gzip.compress(b"ready"))
            return {}, False
        for k in (0, 3, 8):
            self.file(k).write_bytes(b"untouched")
        with patch("prefetch.long_run", side_effect=run), redirect_stdout(StringIO()):
            self.assertEqual(assist_tail(self.work, "primary", limit=2), 2)
            self.assertEqual(assist_tail(self.work, "primary"), 1)
            self.assertEqual(assist_tail(self.work, "primary"), 0)
        self.assertEqual(observed, [self.matrix[i] for i in (9, 7, 6)])
        self.assertEqual([self.file(k).read_bytes() for k in (0, 3, 8)], [b"untouched"]*3)
        self.assertFalse(any(self.work.glob("*.json")))

    def test_parallel_claims(self):
        wait = Barrier(3, timeout=30)
        def run(binary, directory, case):
            wait.wait()
            (directory/(case.key+".csv.gz")).write_bytes(gzip.compress(case.key.encode()))
            return {}, False
        with patch("prefetch.long_run", side_effect=run), redirect_stdout(StringIO()), \
                ThreadPoolExecutor(max_workers=3) as pool:
            jobs = [pool.submit(assist_tail, self.work, "primary", 7) for _ in range(3)]
            self.assertEqual([job.result() for job in jobs], [1]*3)
        self.assertEqual(set(self.folder.iterdir()), {self.file(i) for i in range(7, 10)})
        for i in range(7, 10):
            self.assertEqual(gzip.decompress(self.file(i).read_bytes()), self.matrix[i].key.encode())

    def test_exclude_shared_histories_and_small_guards(self):
        for label in ("transfer", "settings", "stress", "offset", "sigmoid"):
            self.assertRaises(ValueError, assist_tail, self.work, label)
        self.assertRaises(ValueError, assist_tail, self.work, "model", 3)
        self.assertRaises(ValueError, assist_tail, self.work, "cadence", 4, 0)
        self.assertRaises(ValueError, assist_tail, self.folder, "primary")

    def test_failure_leaves_no_data_and_unlocks(self):
        with patch("prefetch.long_run", side_effect=RuntimeError("test run")) as run:
            for _ in range(2):
                self.assertRaises(RuntimeError, assist_tail, self.work, "primary")
            self.assertEqual(run.call_count, 2)
        self.assertFalse(list(self.folder.iterdir()))

    def test_changed_matrix(self):
        with patch("tail_cases.prepare", side_effect=[self.matrix, self.matrix[:-1]]), \
                patch("prefetch.long_run") as run:
            self.assertRaises(ValueError, assist_tail, self.work, "primary")
            run.assert_not_called()
