from copy import deepcopy
import csv
from dataclasses import replace
from io import StringIO
from unittest import TestCase

from fork_runner import table
from metrics import Case, LENGTH
from pool_check import archive_rows, audit, checked, extract
from pool_math import Audit, INITIAL, label, schedule


def fixture(arm="pool"):
    case = Case(arm, 1, 101, "stable", "standard")
    data = [dict(cgm=120+i%2, scale=1.) for i in range(LENGTH)]
    data[20]["cgm"] = None
    data[39]["cgm"] = 200
    for d in data[62:]:
        d["scale"] = .9
    for d in data[93:]:
        d["cgm"] = None
    segment = -1
    records = []
    for step, sec, hour, change, _ in schedule(data):
        if segment != sec:
            pool = Audit(arm)
            segment = sec
        values = [INITIAL]*5
        target, weight = label(1., .2, 1., change, 35.)
        row = dict(step=step, segment=segment, block=hour, inputs=values, weights=list(pool.weights),
                   basal=1., meal=.2, activity=1., change=change, sensitivity=35., value=target,
                   weight=weight, raw=1., factor=1., uncertainty=.1)
        result = pool.observe(values, target, weight)
        row.update(next=values.copy(), forecast=result.forecast, unweighted=result.equal, bound=result.bound)
        data[step].update(factor=1., uncertainty=.1)
        records.append(row)
    return case, data, records


class Evidence(TestCase):
    def test_roundtrip(self):
        for arm in ("pool", "equal"):
            case, data, records = fixture(arm)
            full = audit(case, checked(data, records), full=True)
            small = list(csv.DictReader(StringIO(table(list(archive_rows(case, records))).decode())))
            self.assertEqual(full, audit(case, extract(case, small), full=False))
            self.assertEqual(full["segments"], 4)
            self.assertEqual(full["hours"], 5)
            self.assertEqual(full["bestPath"] is None, arm == "equal")
            with self.assertRaises(ValueError):
                audit(replace(case, seed=111), extract(replace(case, seed=111), small), full=False)

    def test_reject_altered_values(self):
        case, data, rows = fixture()
        for field in ("step", "segment", "block", "basal", "sensitivity", "meal", "change", "activity",
                      "value", "weight", "forecast", "unweighted", "bound", "raw", "factor", "uncertainty"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                wrong = deepcopy(rows)
                wrong[1][field] += .001
                audit(case, checked(data, wrong), full=True)
        for field in ("inputs", "next", "weights"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                wrong = deepcopy(rows)
                wrong[3][field][1] += .001
                audit(case, checked(data, wrong), full=True)
        wrong = deepcopy(rows)
        wrong[0]["uncertainty"] = float("nan")
        with self.assertRaises(ValueError):
            audit(case, checked(data, wrong), full=True)

    def test_reject_missing_extra_and_duplicated_hours(self):
        case, data, rows = fixture()
        for wrong in (rows[:-1], rows[1:], rows+[rows[-1]], rows[:1]+rows, rows[::-1], []):
            with self.assertRaises(ValueError):
                audit(case, checked(data, wrong), full=True)

    def test_reject_replacement_same_mean(self):
        case, data, rows = fixture()
        self.assertEqual(rows[-1]["block"], 1)
        rows[-1]["inputs"][1] += 1e-4
        rows[-1]["inputs"][2] -= 1e-4
        with self.assertRaisesRegex(ValueError, "Retrospective"):
            audit(case, checked(data, rows), full=True)

    def test_reject_missed_reset(self):
        case, data, rows = fixture()
        data[20]["cgm"] = 120
        with self.assertRaises(ValueError):
            audit(case, checked(data, rows), full=True)
