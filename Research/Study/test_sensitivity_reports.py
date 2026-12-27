from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from prefix import sha
from prefix_series import encode
from sensitivity_reports import WORK, check


class Isolation(unittest.TestCase):
    def test_scoped_raw_projection(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            data = root/WORK/"stress"
            data.mkdir(parents=True)
            out = root/"test-output"
            history = root/"stress-trio-history.json"
            original = root/"confirm"
            original.mkdir()
            (original/"sentinel").write_bytes(b"untouched")
            (data/"series.json").write_bytes(b"test")
            (data/"traces").mkdir()
            (data/"traces"/"case").write_bytes(b"raw")
            (root/"stress-controls.json").write_bytes(b"proof")
            (root/"stress-trio.csv").write_bytes(b"cells")
            info = dict(measurements_sha256=sha(b"cells"), series_sha256=sha(b"test"), controls_sha256=sha(b"proof"),
                        followup=[1, 2], batches=list(range(16)))
            history.write_bytes(encode(info))
            visits = []

            def calculate(plan, response, original, cache=None):
                self.assertEqual((plan, response, original), ("stress", 1, True))
                if cache is not None:
                    self.assertNotEqual(cache, root)
                    self.assertEqual((cache/"confirm/traces/case").read_bytes(), b"raw")
                    visits.append(cache)
                return {"test.csv": b"result"}

            with patch("sensitivity_reports.OUTPUT", root), patch("sensitivity_reports.DEST", out), \
                    patch("sensitivity_reports.frozen", return_value=1), \
                    patch("sensitivity_reports.generate", side_effect=calculate):
                self.assertEqual(check(root, True), check(root))
                self.assertEqual(len(visits), 2)
                self.assertFalse(any(path.exists() for path in visits))
                self.assertEqual(list(original.iterdir()), [original/"sentinel"])
                self.assertEqual((original/"sentinel").read_bytes(), b"untouched")
                history.write_bytes(encode(dict(info, followup=[1])))
                with self.assertRaises(ValueError):
                    check(root)
                history.write_bytes(encode(info))
                (data/"series.json").write_bytes(b"changed")
                with self.assertRaises(ValueError):
                    check(root)


if __name__ == "__main__":
    unittest.main()
