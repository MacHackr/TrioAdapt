from copy import deepcopy
from fractions import Fraction
from pathlib import Path
import tempfile
import unittest

from forecast_search import KEYS, COUNTS, DAY, WINDOW, N
from meal_runner import prepare
from meal_search import BASE, CANDIDATES, CONSTANT, COLUMNS, MATRIX, SEEDS, flatten, rank, rank_all, verify
from meal_forks import SEEDS as FIT_SEEDS


def artificial(candidate):
    rows = []
    level = int(candidate == CONSTANT)
    for ident in MATRIX:
        row = dict(zip(KEYS, ident))
        scene = row["scenario"]
        d = DAY if scene != "gap" else 240
        n = 18 if scene != "unannounced" else 12
        row.update({name: 0 for name in COUNTS})
        row.update(tape="aa", observed=6*d, dayTwo=d, outside=20, dayTwoOutside=4)
        if row["policy"] == "fixed":
            if scene in ("up", "down", "rampUp", "rampDown", "reverse", "pulseUp", "pulseDown"):
                row["reactionSteps"] = WINDOW
            if scene.startswith(("brief", "pulse")):
                row["returnSteps"] = WINDOW
        counts, assessed = [0]*4, [0]*4
        counts[level], assessed[level] = n+6, n
        rows.append(dict(summary=row, counts=counts, assessed=assessed))
    return dict(name=candidate[0], index=candidate[1], rows=rows)


class MealSearchTests(unittest.TestCase):
    def setUp(self):
        self.base = verify(artificial(BASE), BASE)
        self.candidate = ("memory", 4)

    def test_matrix_controls_and_transfer(self):
        self.assertEqual(len(MATRIX), 1008)
        self.assertEqual(len(CANDIDATES), 20)
        self.assertEqual(set(SEEDS) & set(FIT_SEEDS), set())
        other = verify(artificial(CONSTANT), CONSTANT, self.base)
        self.assertEqual(tuple(next(flatten(CONSTANT, other))), COLUMNS)
        self.assertEqual(rank(CONSTANT, other, self.base)["priority"], "0")
        self.assertRaises(ValueError, verify, artificial(CONSTANT), BASE)
        self.assertRaises(ValueError, verify, artificial(self.candidate), self.candidate)

    def test_tampering(self):
        for mutation in ("coverage", "repeated", "stimuli", "negative", "excess", "other", "fixed", "wrong"):
            result = artificial(CONSTANT)
            item = result["rows"][0]
            if mutation == "coverage":
                item["summary"]["observed"] -= 1
            if mutation == "repeated":
                result["rows"][1] = item
            if mutation == "stimuli":
                item["summary"]["tape"] = "ee"
            if mutation == "negative":
                item["counts"] = [-1, 24, 1, 0]
            if mutation == "excess":
                item["counts"][1] += 1
            if mutation == "other":
                item["counts"] = [24, 0, 0, 0]
            if mutation == "fixed":
                item["summary"]["edits"] = 1
            if mutation == "wrong":
                result["rows"][-1]["summary"]["seed"] = 9201
            with self.subTest(mutation=mutation), self.assertRaises(ValueError):
                verify(result, CONSTANT, self.base)

    def test_priority_does_not_cancel(self):
        cells = verify(artificial(self.candidate), self.candidate, self.base)
        self.base[MATRIX[-1]]["summary"].update(rescues=4, modelLow=3)
        cells[MATRIX[0]]["summary"].update(rescues=1, modelLow=2, low=1)
        result = rank(self.candidate, cells, self.base)
        self.assertEqual(Fraction(result["priority"]), Fraction(100*(2*4+6), N*336)+Fraction(4, 5*336))
        self.assertEqual(result["hov_priority"], "0")
        self.assertLess(result["hov_delta_rescues"], 0)

    def test_selection_restricted_to_memory(self):
        expensive = deepcopy(self.base)
        expensive[MATRIX[-1]]["summary"]["rescues"] += 2
        data = {c: (expensive if c[0] == "memory" else self.base) for c in CANDIDATES}
        ranking, winner = rank_all(data)
        self.assertEqual((winner["arm"], winner["index"]), ("memory", 0))
        self.assertGreater(Fraction(winner["priority"]), 0)
        self.assertEqual(ranking[2]["priority"], "0")
        data["memory", 6] = self.base
        self.assertEqual(rank_all(data)[1]["index"], 6)
        del data[CONSTANT]
        self.assertRaises(ValueError, rank_all, data)

    def test_cache(self):
        with tempfile.TemporaryDirectory() as work:
            folder = Path(work)
            source = folder/"release"
            source.write_bytes(b"fixture")
            prepare(folder/"cache", source)
            prepare(folder/"cache", source)
            source.write_bytes(b"changed")
            self.assertRaises(ValueError, prepare, folder/"cache", source)
