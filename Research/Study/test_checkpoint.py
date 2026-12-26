from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import tempfile
from unittest import TestCase
from unittest.mock import patch

from campaign import cases
from checkpoint import complete_blocks, verified


class CheckpointTests(TestCase):
    def test_requires_contiguous_whole_subjects_and_ignores_part_files(self):
        plan = cases("primary", ["trio"])
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            for i, case in enumerate(plan[:120]):
                suffix = ".part" if i == 42 else ""
                (folder / (case.key + ".csv.gz" + suffix)).touch()
            self.assertEqual(list(complete_blocks(plan, folder)), plan[:40])
            (folder / (plan[42].key + ".csv.gz")).touch()
            self.assertEqual(list(complete_blocks(plan, folder)), plan[:120])

    def test_cache_identity_checked_before_any_export(self):
        plan = cases("model", ["trio"])
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            (folder / "trio-study").write_bytes(b"probe")
            digest = hashlib.sha256(b"probe").hexdigest()
            base = {"plan": "model", "tz": "Europe/Berlin", "cases": [asdict(c) for c in plan], "binary_sha256": digest}
            path = folder / "model-trio.json"
            path.write_text(json.dumps(base))
            self.assertRaises(ValueError, verified, folder, "model", "trio", "TA01")
            with patch("checkpoint.BINARIES", {"TA01": digest}):
                self.assertEqual(verified(folder, "model", "trio", "TA01"), plan)
                for change in ({"tz": "UTC"}, {"cases": base["cases"][:-1]}, {"binary_sha256": "0"*64}):
                    path.write_text(json.dumps({**base, **change}))
                    self.assertRaises(ValueError, verified, folder, "model", "trio", "TA01")
