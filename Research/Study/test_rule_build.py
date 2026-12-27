from unittest import TestCase
from unittest.mock import patch

from review_bounds import Day, GRID, STANDARD
from rule_build import AFTER, BEFORE, DIGEST, patched


class BuildTests(TestCase):
    def test_patch_changes_only_one_observer(self):
        old = ("first\n"+BEFORE+"\nlast").encode()
        with patch("rule_build.digest", return_value=DIGEST):
            actual = patched(old)
            self.assertEqual(actual.replace(AFTER.encode(), BEFORE.encode()), old)
            for x in (old+old, b"", actual):
                self.assertRaises(ValueError, patched, x)
        self.assertRaises(ValueError, patched, old)

    def test_standard_whole_counts(self):
        # The 4% low, 1% very low, 25% high and <1% low conditions for a full day.
        for n in range(289):
            self.assertEqual((n*100 > 4*288, n*100 > 288, n*100 > 25*288, n*100 < 288),
                             (n >= STANDARD.low, n >= STANDARD.very, n >= STANDARD.high, n <= STANDARD.max_low))

    def test_all_rules_have_the_same_precedence(self):
        for r in GRID:
            for low in (r.max_low, r.max_low+1, r.low-1, r.low):
                for very in (0, min(low, r.very-1), min(low, r.very)):
                    for high in (r.high-1, r.high):
                        down = low*100 >= r.low*100 or very*100 >= r.very*100
                        up = high*100 >= r.high*100 and low*100 <= r.max_low*100
                        self.assertEqual(r.request(Day(low, very, high)), -1 if down else 1 if up else 0)
