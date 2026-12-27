from dataclasses import replace
import gzip
import json
import unittest
from unittest.mock import patch

from app_data import FAMILIES
from clock_report import (EXPECTED, ARMS, FORMAT, build, pack_bytes, raw_trace, read_pack,
                          project, verify_record)
from metrics import Case, DAY, exposure, timing

CASE = Case("adapt", 3, 4101, "down", "standard")
DIGEST = "1" * 64


def valid():
    n = 6 * DAY
    cgm = [100] * n
    trace = dict(cgm=cgm, changes=[[0, 2]], edits=[DAY], rescueCount=0,
                 factors=[1.0]*n, preFactor=1.0, sha256=DIGEST)
    expected = dict(exposure(cgm), edits=1, rescues=0, sha256=DIGEST, plasma_tbr54=0, plasma_tbr70=0,
                    plasma_tir=100, plasma_tar180=0, **timing(CASE.scenario, trace["factors"], 1))
    for day in range(1, 7):
        for metric in ("tir", "tbr70", "tbr54"):
            expected[f"d{day}_{metric}"] = expected[metric]
    return trace, expected


class ClockReportTests(unittest.TestCase):
    def test_exact_family_list(self):
        self.assertEqual(set(EXPECTED), set(FAMILIES))
        self.assertEqual(sum(EXPECTED.values()), 1016)
        self.assertEqual({ARMS[k] for k in EXPECTED}, {"adapt", "combined", "memory", "regime"})
        with self.assertRaises(ValueError):
            build("primary", raw=False, write=True)
        for invalid in (replace(CASE, arm="trio"), replace(CASE, option="quest")):
            with self.assertRaises(ValueError):
                raw_trace("primary", invalid)

    def test_archived_payload(self):
        trace, _ = valid()
        record = dict(plan="primary", arm=CASE.arm, cases={CASE.key: trace}, format=FORMAT)
        saved = pack_bytes(record)
        self.assertEqual(saved, pack_bytes(record))
        self.assertEqual(read_pack(saved, "primary", [CASE])[CASE.key], trace)
        for changed in (dict(plan="validation"), dict(arm="ablation"), dict(format=True),
                        dict(cases={}), dict(unexpected=1)):
            with self.assertRaises(ValueError):
                read_pack(pack_bytes({**record, **changed}), "primary", [CASE])
        other = gzip.compress(json.dumps(record).encode())
        with self.assertRaises(ValueError):
            read_pack(other, "primary", [CASE])

    def test_display_rejects_mixed_fields(self):
        trace, expected = valid()
        verify_record(trace, CASE, expected)
        for delta in (dict(cgm=trace["cgm"][:-1]), dict(cgm=[None]+trace["cgm"][1:]),
                      dict(factors=[True]*DAY*6), dict(preFactor=True), dict(rescueCount=False),
                      dict(edits=[1]), dict(sha256="0"*64), dict(changes=[[0, 1]]),
                      dict(changes=[[0, 2], [4, 2]]), dict(action=0)):
            with self.assertRaises(ValueError):
                verify_record({**trace, **delta}, CASE, expected)
        with self.assertRaises(ValueError):
            verify_record(trace, CASE, dict(expected, d2_tir=99))

    def test_derived_only_from_linked_observations(self):
        trace, expected = valid()
        raw = [dict(factor=9)] * DAY + [dict(factor=1)] * DAY + [
            dict(cgm=100, factor=1.0, rescue=0, plasma=100, review="down" if i == DAY else "none")
            for i in range(DAY*6)]
        expected["stimuli"] = "2"*64
        with patch("clock_report.score", return_value=expected), patch("clock_report.parse", return_value=raw):
            self.assertEqual(project(b"demo", CASE, expected), trace)
            for k in ("stimuli", "sha256"):
                with self.assertRaises(ValueError):
                    project(b"demo", CASE, {**expected, k: "3"*64})


if __name__ == "__main__":
    unittest.main()
