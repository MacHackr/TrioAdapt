from contextlib import redirect_stdout
import io
from pathlib import Path
import tempfile
import unittest

from campaign import write_summary
from forecast_freeze import integer, same_record, source, stage_ranking
from forecast_search import FIELDS, order, rank, verify
from test_forecast_search import fixture


class FreezeTests(unittest.TestCase):
    def test_integers_and_sorted_fields(self):
        for bad in ["1.0", " 03", "+0", "NaN", "-0"]:
            self.assertRaises(ValueError, integer, bad)
        self.assertEqual(integer("-1"), -1)
        self.assertTrue(same_record({"n": "504", "priority": "1/2"}, {"n": 504, "priority": "1/2"}))
        self.assertFalse(same_record({"n": "504", "priority": "0.5"}, {"n": 504, "priority": "1/2"}))
        self.assertFalse(same_record({"index": "0", "score": "0.100001"}, {"index": 0, "score": .1}))
        self.assertFalse(same_record({"n": "504", "score": "0.1"}, {"score": .1, "n": 504}))

    def test_roundtrip_and_tampering(self):
        with tempfile.TemporaryDirectory() as d, redirect_stdout(io.StringIO()):
            path = Path(d)
            indices = [0, 3, 512]
            original = fixture()
            base = verify(original, 1, -1)
            candidates = [fixture(i) for i in indices]
            candidates[0]["rows"][0]["modelLow"] += 1
            rows = [{"index": c["index"], **{k: row[k] for k in FIELDS}}
                    for c in [original, *candidates] for row in c["rows"]]
            ranking = sorted([rank(c, base) for c in candidates], key=order)
            counts = path / "stage1-counts.csv"
            table = path / "stage1-ranking.csv"
            write_summary(counts, rows)
            write_summary(table, ranking)
            self.assertEqual(stage_ranking(path, 1, indices)[0]["index"], 3)
            self.assertRaises(ValueError, stage_ranking, path, 1, [0, 3])
            write_summary(table, ranking[::-1])
            self.assertRaises(ValueError, stage_ranking, path, 1, indices)
            write_summary(table, ranking)
            rows[0]["modelLow"] += 1
            write_summary(counts, rows)
            self.assertRaises(ValueError, stage_ranking, path, 1, indices)

    def test_generated_extension(self):
        swift = source(0)
        self.assertIn("extension TrioAdapt.ForecastOptions", swift)
        self.assertIn("span: 6,", swift)
        self.assertIn("halfLife: 36.0,", swift)
        self.assertNotEqual(source(512), swift)


if __name__ == "__main__":
    unittest.main()
