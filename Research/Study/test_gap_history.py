from unittest import TestCase

from gap_history import characterize
from metrics import DAY, HOUR, LENGTH, START


class GapHistoryTests(TestCase):
    def missing(self, clock):
        return [i >= START and (i-START+clock-25) % (12*HOUR) < 3 for i in range(LENGTH)]

    def test_constant_after_first_missing_and_shifted_clock(self):
        for clock in (0, 25, 26, 169, 210, 287):
            series = [1.0]*LENGTH
            gaps = self.missing(clock)
            record = characterize("stable", clock, series, gaps)
            self.assertEqual(record["max_consecutive_observations"], 141)
            self.assertEqual(record["first_missing_min"], (gaps.index(True)-START)*5)
            self.assertEqual(record["false_shift"], 0)
            self.assertEqual(record["changes_after_first_missing"], 0)
            gaps[START+DAY] = not gaps[START+DAY]
            self.assertRaises(ValueError, characterize, "stable", clock, series, gaps)

    def test_a_persisting_shift_can_confirm_a_hit_after_learning_stops(self):
        values = [1.0]*(START+HOUR) + [1.2]*(LENGTH-START-HOUR)
        record = characterize("pulseUp", 0, values, self.missing(0))
        # The registered endpoint is at least 58 of 72 readings. There are 60 in the first window.
        self.assertEqual(record["response_h"], 6)
        self.assertEqual(record["hit_confirmed_after_loss"], 1)
        self.assertEqual(record["changes_after_first_missing"], 0)
        self.assertEqual(record["outside_return_band_at_end"], 1)
        self.assertIsNone(record["return_h"])
        values[-2] = .9
        record = characterize("pulseUp", 0, values, self.missing(0))
        self.assertEqual(record["changes_after_first_missing"], 2)
        self.assertEqual(record["last_change_min"], (LENGTH-START-1)*5)
        self.assertAlmostEqual(record["largest_difference"], .3)
