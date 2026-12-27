"""Cross-check the independent reconstruction with adversarial and mixed outcome patterns."""
from copy import deepcopy
from random import Random
import unittest

from joint_tables import tables
from joint_verify import audit
from test_joint_tables import worlds


def mixed(units):
    rng = Random(50137)
    data = worlds(units)
    for case, row in data.items():
        row["response_h"] = 6
        if case.scenario == "stable":
            row.update(false_shift=rng.randint(0, 1), response_h=None, hit24=None)
        if case.scenario.startswith("pulse") and rng.randrange(2):
            row.update(return_h=None)
        if case.policy == "standard":
            row["edits"] = rng.randrange(4)
        counts = [0, 0, 0]
        for day in range(1, 7):
            values = [rng.randint(160, 250), rng.randint(8, 24), rng.randint(0, 7)]
            counts = [a+b for a,b in zip(counts, values, strict=True)]
            for name, value in zip(("tir","tbr70","tbr54"), values, strict=True):
                row[f"d{day}_{name}"] = value * 100 / 288
        for name, value in zip(("tir","tbr70","tbr54"), counts, strict=True):
            row[name] = value * 100 / 1728
            row["plasma_"+name] = (value+1) * 100 / 1728
        row["rescues"] = rng.randint(0, 4)
    return data


class IndependentCalculation(unittest.TestCase):
    def test_both_start_settings_and_multiple_contrasts(self):
        units = [(s,r) for s in range(401, 405) for r in (9301,9302)]
        settings = "offset", units, mixed(units), [("a","b"), ("b","a")]
        evidence = tables(*settings)
        audit(*settings, evidence)
        changed = deepcopy(evidence)
        changed["summary"][0]["reference_active"] += 1
        self.assertRaises(ValueError, audit, *settings, changed)

    def test_every_value_is_verified(self):
        units = [(1, 7)]
        settings = "primary", units, mixed(units), [("a", "b")]
        evidence = tables(*settings)
        audit(*settings, evidence)
        for name, items in evidence.items():
            row = items[0]
            for key, value in row.items():
                with self.subTest(table=name, field=key):
                    row[key] = value + 1 if isinstance(value, int) else value+"!"
                    self.assertRaises(ValueError, audit, *settings, evidence)
                    row[key] = value

    def test_missing_and_duplicate_rows_fail_closed(self):
        units = [(1, 7), (2, 7)]
        settings = "primary", units, mixed(units), [("a", "b")]
        for name in ("cases", "profiles", "summary", "directions"):
            result = tables(*settings)
            result[name].pop()
            self.assertRaises(ValueError, audit, *settings, result)
            result[name].append(result[name][0])
            self.assertRaises(ValueError, audit, *settings, result)


if __name__ == "__main__":
    unittest.main()
