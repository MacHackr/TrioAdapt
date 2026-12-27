from fractions import Fraction
import unittest

from deferral import FEATURES, TOTAL
from deferral_fit import outcome
from deferral_regression import DOMAINS, Difference, choose, compare, fit, thresholds
from deferral_verify import GRID, apply, coefficients, compare as check, observations


class Verification(unittest.TestCase):
    def test_exact_and_rectangular_regressions_agree(self):
        rows = [dict(available=False, x=[0]*15, y=None)]
        for i in range(41):
            xs = [100] + [(i*47+k*23)%201 - 100 for k in range(len(FEATURES)-1)]
            rows.append(dict(available=True, x=xs, y=(-100, 0, 100)[i%3]))
        result = fit([(row["x"], row["y"]) for row in rows[1:]])
        self.assertLess(coefficients(rows, result.weights), 1e-10)
        apply(rows, result.fixed)
        self.assertIsNone(rows[0]["score"])
        self.assertEqual(tuple(r["score"] for r in rows[1:]), result.scores)
        with self.assertRaises(ValueError):
            coefficients(rows, (Fraction(0),)*15)

    def test_objectives_and_denominators(self):
        original, alternative = [], []
        for i, d in enumerate(DOMAINS):
            for j in range(12+i*3):
                delta = [(i+j+3*k)%7-3 if j else 0 for k in range(6)]
                rescues = [-1, 0, 0, 1][j%4] if j else 0
                changes = [-1, 0, 1][j%3] if j else 0
                loss = int(max(*delta, rescues, changes) > 0)
                label = -100 if loss else int(changes < 0)*100
                is_change = j % 4 != 0
                score = (i+j)%5 if j else None
                original.append(Difference(d, j != 0, is_change, score, label if j else None,
                                            tuple(Fraction(v*100, TOTAL) for v in delta), rescues, changes))
                alternative.append(dict(group=d, available=j != 0, score=score, due=is_change,
                                        measures=[*(v*(GRID//TOTAL) for v in delta), rescues, changes, loss]))
        bounds = thresholds([x.score for x in original if x.eligible])
        official = compare(original, bounds)
        options, winner = check(alternative, bounds)
        self.assertEqual(options, [outcome(o) for o in official])
        self.assertEqual(winner, outcome(choose(official)))

    def test_only_development_files(self):
        for other in ("test", "primary", "transfer", "pilot", "other"):
            with self.assertRaises(ValueError):
                observations(other)


if __name__ == "__main__":
    unittest.main()
