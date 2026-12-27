import itertools
import unittest

import app_plasma as ap


class AppPlasmaTests(unittest.TestCase):
    def test_strict_boundaries(self):
        points = [53.99999, 54, 69.9999, 70, 180, 180.00001]
        self.assertEqual(ap.bands(points), [[0, 0], [1, 1], [3, 2], [5, 3]])
        for v in (0, -1, float("inf"), float("nan")):
            with self.assertRaises(ValueError):
                ap.band(v)

    def test_roundtrip(self):
        values = [53, 54, 70, 181]
        for n in range(1, 7):
            for indices in itertools.product(range(4), repeat=n):
                bands = ap.bands(values[i] for i in indices)
                self.assertEqual(tuple(ap.reconstruct(bands, n)), indices)

    def test_reject_invalid_transitions(self):
        for changes in ([], [[1, 0]], [[0, 1], [1, 1]], [[0, 1], [0, 0]], [[0, 1], [6, 0]],
                        [[False, 1]], [[0, True]], [[0, 1.0]], [[0, 0], [3, 2], [2, 0]], [[0, 4]],
                        [[0, -1]], [[0, 1, 2]], [[0, None]], [None]):
            with self.assertRaises(ValueError):
                ap.reconstruct(changes, 6)

    def test_missing_is_separate(self):
        sensor = [42, 42, 54, 70, None, None, 100, 54]
        model = [0, 2, 0, 1, 0, 2, 2, 3]
        self.assertEqual(ap.overlap(sensor, model, 70), ap.Overlap(10, 10, 5, 5, 5, 5))
        self.assertEqual(ap.overlap(sensor, model, 54), ap.Overlap(5, 5, 5, 5, 5, 15))
        with self.assertRaises(ValueError):
            ap.overlap(sensor, model[1:], 70)

    def test_counts_and_trace_key_must_match(self):
        trace = dict(cgm=[73] * ap.INTERVALS, sha256="d"*64)
        expected = dict(sha256=trace["sha256"], plasma_tir=100, plasma_tbr70=0, plasma_tbr54=0, plasma_tar180=0)
        data = dict(sha256=trace["sha256"], changes=[[0, 2]])
        self.assertEqual(ap.verify(trace, data, expected)[1]["neither"], 8640)
        with self.assertRaises(ValueError):
            ap.verify(trace, dict(data, changes=[[0, 1]]), expected)
        with self.assertRaises(ValueError):
            ap.verify(trace, dict(data, sha256="f"*64), expected)
        with self.assertRaises(ValueError):
            ap.verify(trace, dict(data, extra=42), expected)
        with self.assertRaises(ValueError):
            ap.archive(b"wrong trajectory", trace)
        with self.assertRaises(ValueError):
            ap.run("primary", raw=False, write=True)


if __name__ == "__main__":
    unittest.main()
