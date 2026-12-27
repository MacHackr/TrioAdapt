from copy import deepcopy
import gzip
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from phone_replay import (
    CASES, FIELDS, ROOT, SOURCE, audit_line, check_plasma, parse, paths, save, validate, zip_data,
)


class AppReplayTests(unittest.TestCase):
    def setUp(self):
        # An archived fixture for validation tests only. A producer never uses this fixture.
        self.case = CASES["validation"]
        sensor, model = paths(self.case)
        self.signal, self.model = parse(sensor.read_bytes()), parse(model.read_bytes())
        self.item = {key: self.signal["cases"][self.case.key][key] for key in FIELDS}
        self.item.update(series=self.case.series, key=self.case.key, steps=list(range(12, 2305, 12)),
                         changes=self.model["cases"][self.case.key]["changes"])

    def test_selected_cases(self):
        self.assertEqual(len(CASES), 7)
        self.assertEqual(len({case.series for case in CASES.values()}), len(CASES))
        for case in CASES.values():
            with self.subTest(case=case):
                pack = parse(paths(case)[0].read_bytes())
                self.assertIn(case.key, pack["cases"])
                self.assertIn(str(case.seed), (ROOT / "Research/PHONE_REPLAY.md").read_text())
        self.assertEqual(CASES["stress"].key, "gap-fixed")
        self.assertEqual(CASES["cadence"].key, "pulseUp-spaced")

    def test_production_receives_no_archive_path(self):
        text = SOURCE.read_text()
        branch = text.split('if args[0] == "produce", args.count == 6 {')[1].split('} else if args[0] == "audit"')[0]
        self.assertIn("trial.events(recomputeReference: true)", branch)
        self.assertIn("!archived, steps == expected", branch)
        for word in ("readPack", "contentsOf", "Bundle.", "ReferenceDisplay", ".reference()", ".run("):
            self.assertNotIn(word, branch)

    def test_fixture(self):
        row = audit_line(self.case, self.item, json.dumps(self.item).encode())
        self.assertEqual((row["displayed"], row["missing"], row["hours"]), (1728, 0, 192))

    def test_corruption(self):
        for name, value in [("steps", self.item["steps"][1:]), ("steps", self.item["steps"][::-1]),
                            ("series", "TA01-9-4104"), ("changes", []), ("changes", [[1, 2]]),
                            ("changes", [[0, 1], [1, 1]]), ("changes", [[0, 1], [1728, 2]]),
                            ("changes", [[0, 4]]), ("factors", [1] * 1727), ("preFactor", float("nan")),
                            ("rescueCount", -1), ("edits", [9, 9]), ("cgm", [None]*1728), ("other", 1)]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                validate({**self.item, name: value}, self.case)

    def test_all_fields_compared(self):
        for name in sorted(FIELDS):
            altered = deepcopy(self.signal)
            altered["cases"][self.case.key][name] = None
            with self.subTest(name=name), self.assertRaises(ValueError):
                check_plasma(self.item, self.case, altered, self.model)
        other = next(key for key in self.model["cases"] if key != self.case.key)
        for name in ("revision", "pack", "format", "zone", "source", "other"):
            altered = deepcopy(self.model)
            if name == "zone":
                altered["cases"][self.case.key]["changes"] = [[0, 3]]
            elif name in ("source", "other"):
                key = self.case.key if name == "source" else other
                altered["cases"][key]["sha256"] = "0"*64
            else:
                altered[name] = "incorrect"
            with self.subTest(name=name), self.assertRaises(ValueError):
                check_plasma(self.item, self.case, self.signal, altered)

    def test_exact_record_recovery(self):
        raw = json.dumps(self.item, sort_keys=True).encode()
        with self.assertRaises(ValueError):
            parse(b'{"x":0,"x":1}')
        self.assertEqual(gzip.decompress(zip_data(raw)), raw)
        self.assertEqual(zip_data(raw), zip_data(raw))
        with TemporaryDirectory() as temp:
            path = Path(temp) / "sample.json.gz"
            save(path, zip_data(raw))
            save(path, zip_data(raw))
            with self.assertRaises(ValueError):
                save(path, zip_data(b"changed"))
            self.assertEqual(gzip.decompress(path.read_bytes()), raw)
