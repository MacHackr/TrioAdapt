from dataclasses import replace
import json
from unittest import TestCase

from metrics import Case, LENGTH, score
from prefix import HEADER
from schedule_check import CLOCKS, audit, compare_direct, endpoints, inspect, losses, metadata


def quiet(mask):
    fields = bytearray(HEADER)
    for i in range(LENGTH):
        event = "stable" if i in CLOCKS and mask & (1 << CLOCKS.index(i)) else "none"
        row = (f"{i},105,104.0,103.0,1.0,1.0,1.0,0.0,0.0,0.0,{event},1.0,0.0,1.0,0.0,"
               "waiting,,,1.0,0.0,0.0,0.08333333333333333\n")
        fields.extend(row.encode())
    return bytes(fields)


class ScheduleReconstructionTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.case = Case("combined", 3, 4101, "stable", "fixed")
        cls.levels = {k: dict(tenths=k, hourly=k/10, scale=k/10, sensitivity=40., gramsPerUnit=10.)
                      for k in range(7, 14)}
        cls.proof = dict(offered=0, possible=0, executed=0)
        cls.raw = quiet(0)
        cls.outcome = audit(cls.case, cls.raw, cls.proof, cls.levels)
        cls.doc = dict(subject=3, seed=4101, scenario="stable", arm="combined", response=12, filter=31,
                       meal=5, profiles=list(cls.levels.values()), paths=[cls.proof], direct=False)

    def test_exact_bytes_of_ineffective_appointments(self):
        item, = inspect(self.case, self.raw, json.dumps(self.doc), 12, False)
        self.assertEqual(len(item.labels), 32)
        self.assertEqual(item.branch.loss, (0,)*25)
        direct = []
        for m in range(32):
            raw = quiet(m)
            self.assertEqual(item.render(m), raw)
            direct.append(replace(item, branch=replace(item.branch, offered=m), raw=raw))
        self.assertEqual(compare_direct([item], direct), sum(len(x.raw) for x in direct))
        direct[5] = replace(direct[5], raw=quiet(0))
        self.assertRaises(ValueError, compare_direct, [item], direct)
        self.assertRaises(ValueError, compare_direct, [item], direct[:-1])

    def test_explicit_and_unavailable_prior_endpoints(self):
        rows = {}
        for name, mask in (("fixed", 0), ("standard", 31), ("spaced", 10)):
            c = replace(self.case, policy=name)
            rows[c] = score(c, quiet(mask))
        self.assertEqual(set(endpoints(self.case, [self.outcome], rows)), {"fixed", "standard", "spaced"})
        rows.pop(c)
        self.assertEqual(set(endpoints(self.case, [self.outcome], rows)), {"fixed", "standard"})
        rows[self.case]["sha256"] = "9"*64
        self.assertRaises(ValueError, endpoints, self.case, [self.outcome], rows)

    def test_reject_tampering(self):
        self.assertRaises(ValueError, losses, [])
        self.assertRaises(ValueError, metadata, dict(self.doc), self.case, 11, False)
        self.assertRaises(ValueError, metadata, dict(self.doc, direct=True), self.case, 12, True)
        self.assertRaises(ValueError, audit, self.case, self.raw, dict(self.proof, possible=1), self.levels)
        self.assertRaises(ValueError, audit, self.case, quiet(1), self.proof, self.levels)
        for changed in (self.raw[:-1], self.raw.replace(b"none,1.0", b"none,1.1", 1),
                        self.raw.replace(b"none,1.0,0.0", b"none,1.0,15.0", 1),
                        self.raw.replace(b",105,", b",,", 1)):
            self.assertRaises(ValueError, audit, self.case, changed, self.proof, self.levels)
