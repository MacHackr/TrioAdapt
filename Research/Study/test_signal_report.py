from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from signal_report import binary, concordance, select, totals


class SignalReport(TestCase):
    def test_bad_match(self):
        key = (3, 4101, "pulseUp")
        clocks = {("pulseUp", "up"): dict(first_tick=101, by24=1, hit=1),
                  ("pulseUp", "return"): dict(by24=0)}
        goals = {key: dict(signal="0")}
        limits = {"adapt": {key: dict(response_tick="101", by24="1", by_end="1")}}
        concordance(key, "adapt", clocks, goals, limits)
        for field in ("response_tick", "by24", "by_end"):
            copy = dict(limits["adapt"][key])
            copy[field] = "0"
            with self.assertRaises(ValueError):
                concordance(key, "adapt", clocks, goals, {"adapt": {key: copy}})
        goals[key]["signal"] = "1"
        with self.assertRaises(ValueError):
            concordance(key, "adapt", clocks, goals, limits)

    def test_binary(self):
        for v in ("1.0", "", 0, "2", " 1"):
            with self.assertRaises(ValueError):
                binary(dict(hit=v), "hit")

    def test_null_not_counted_as_failure(self):
        with self.assertRaises(ValueError):
            totals([dict(a=None), dict(a=0)], ["a"])
        self.assertEqual(totals([dict(a=None, b=1), dict(a=None, b=0)], ["a", "b"]), dict(a=None, b=1))

    def test_unique(self):
        from unittest.mock import patch
        with TemporaryDirectory() as work, patch("signal_report.RESULTS", Path(work)):
            path = Path(work)/"sample.csv"
            path.write_text("subject,seed,scenario\n3,4101,up\n3,4101,up\n")
            with self.assertRaises(ValueError):
                select(path, {}, lambda _: True)
