from hashlib import sha256
import gzip
from pathlib import Path
from tempfile import TemporaryDirectory
from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import patch

from meal_timing import N, WINDOWS, load_trace, partition, summarize, verify, window
from metrics import START, LENGTH


def tape():
    return [dict(plasma=180, cgm=70, reported=0, rescue=0) for _ in range(LENGTH)]


def original():
    return dict(tir=100, tbr70=0, tbr54=0, tar180=0, plasma_tir=100, plasma_tbr70=0,
                plasma_tbr54=0, plasma_tar180=0, rescues=0)


class MealTimingTests(TestCase):
    def test_transfer_separates_reference_and_both_predictive_archives(self):
        with TemporaryDirectory() as directory, patch("meal_timing.parse", side_effect=lambda raw: raw):
            root = Path(directory)
            for arm, folder in (("adapt", "transfer"), ("combined", "retrospective"), ("trio", "transfer-reference")):
                traces = root / folder / "traces"
                traces.mkdir(parents=True)
                raw = arm.encode("ascii")
                (traces / "probe.csv.gz").write_bytes(gzip.compress(raw))
                item = SimpleNamespace(arm=arm, key="probe")
                self.assertEqual(load_trace(root, "transfer", item, {"sha256": sha256(raw).hexdigest()}), raw)
                self.assertRaises(ValueError, load_trace, root, "transfer", item, {"sha256": "0"*64})

    def test_strictly_prior_and_nonoverlapping(self):
        for lag, i in ((1, 0), (12, 0), (13, 1), (36, 1), (37, 2), (60, 2), (61, 3), (None, 3)):
            self.assertEqual(window(lag), WINDOWS[i])
        self.assertRaises(ValueError, window, 0)
        rows = tape()
        rows[START-60]["reported"] = 40
        rows[START].update(reported=50, cgm=50)
        rows[START+12].update(rescue=15, plasma=53)
        rows[START+13].update(cgm=181)
        parts = partition(rows)
        self.assertEqual([x["ticks"] for x in parts.values()], [12, 24, 25, N-61])
        self.assertEqual(parts[WINDOWS[2]]["tbr54"], 1)
        self.assertEqual(parts[WINDOWS[1]]["tar180"], 1)
        self.assertEqual(parts[WINDOWS[0]]["rescues"], 1)
        self.assertEqual(parts[WINDOWS[0]]["plasma_tbr54"], 1)
        verify(parts, dict(tir=100*(N-2)/N, tbr70=100/N, tbr54=100/N, tar180=100/N,
                           plasma_tir=100*(N-1)/N, plasma_tbr70=100/N, plasma_tbr54=100/N,
                           plasma_tar180=0, rescues=1))

    def test_missing_and_changed_evidence(self):
        rows = tape()
        verify(partition(rows), original())
        rows[-1]["rescue"] = 15
        self.assertRaises(ValueError, verify, partition(rows), original())
        rows[-1].update(cgm=54, rescue=0)
        self.assertRaises(ValueError, verify, partition(rows), original())
        rows[-1]["cgm"] = None
        self.assertRaises(ValueError, partition, rows)

    def test_no_events_leave_share_undefined(self):
        parts = partition(tape())
        rows = [dict(plan="primary", arm="combined", scenario="up", subject=7,
                     seed=1, minutes=w, **cell) for w, cell in parts.items()]
        report = summarize(rows)
        self.assertIsNone(report[0]["tbr54_pct"])
        self.assertIsNone(report[-1]["tbr70_share"])
        self.assertEqual(report[-1]["tir_pct"], 100)
        self.assertEqual(report[-1]["tbr54_pct"], 0)
        self.assertRaises(ValueError, summarize, rows + rows)
        self.assertRaises(ValueError, summarize, rows[1:])
