import random
from itertools import product
import unittest

from certainty import ALL, DOWN, EDIT, KEEP, LEADS, UP, band, clock, pack, possibilities, prefixes, unpack
from certainty_oracle import endings, enumerate_endings, read_clock, traceback
from metrics import DAY


class Timeline(unittest.TestCase):
    def checked(self, tape, locked=False):
        states = tuple(prefixes(tape, locked))
        reverse = tuple(traceback(tape, locked))
        self.assertEqual(states[::-1], reverse)
        actual = clock(states)
        self.assertEqual(actual, read_clock(reverse))
        self.assertEqual(actual.invited(0), int(actual.action != "keep"))
        self.assertEqual(actual.fields()["mask_0"], states[-1])
        return actual

    def test_roundtrip(self):
        self.assertEqual([band(v) for v in [39, 53, 54, 69, 70, 180, 181, 400]], [0, 0, 1, 1, 2, 2, 3, 3])
        data = (0, 1, 2, 3)*72
        self.assertEqual(pack(data), "Gxsb"*24)
        self.assertEqual(unpack(pack(data)), data)
        for v in [38, 401, 69.9, True, None]:
            with self.assertRaises(ValueError):
                band(v)
        with self.assertRaises(ValueError):
            unpack(pack(data)[:-4])
        with self.assertRaises(ValueError):
            pack([None]+list(data[1:]))

    def test_every_day_ends_once(self):
        rng = random.Random(180025)
        for missing in (0, 1, 10, 28, 29, 100, DAY):
            for _ in range(20):
                tape = [None]*missing + rng.choices((0, 1, 2, 3), (1, 3, 71, 25), k=DAY-missing)
                rng.shuffle(tape)
                end = self.checked(tape)
                self.assertEqual(sum(m & EDIT != 0 for m in end.masks), sum(end.invited(t) for t in LEADS))
                if missing > 28:
                    self.assertEqual(end.action, "keep")
                self.assertEqual(self.checked(tape, True).certain, DAY*5)

    def test_forced_change_requires_enough_observations(self):
        down = self.checked([0]*3+[2]*285)
        self.assertEqual((down.action, down.certain, down.direction), ("down", 140, 1425))
        self.assertEqual(down.invited(360), 1)
        down = self.checked([None]*28+[0]*260)
        self.assertEqual(down.certain, 0)
        self.assertEqual(self.checked([0]*DAY, True).action, "keep")
        self.assertEqual(self.checked([2]*DAY).certain, 10)

    def test_late_upward_certainty(self):
        up = self.checked([3]*73+[2]*215)
        self.assertEqual((up.action, up.certain, up.direction), ("up", 10, 10))
        self.assertEqual(up.masks[LEADS.index(15)], ALL)
        for low in range(3):
            up = self.checked([3]*73+[1]*low+[2]*(215-low))
            self.assertEqual((up.action, up.certain), ("up", 10-5*low))
        none = self.checked([3]*73+[1]*3+[2]*212)
        self.assertEqual(none.action, "keep")
        self.assertEqual(none.invited(10), 0)

    def test_endpoints_and_late_errors(self):
        self.assertEqual(possibilities(288, 0, 0, 72, 0, False), KEEP)
        self.assertEqual(possibilities(288, 0, 0, 73, 0, False), UP)
        self.assertEqual(possibilities(288, 2, 2, 73, 0, False), UP)
        self.assertEqual(possibilities(288, 3, 2, 73, 0, False), KEEP)
        self.assertEqual(possibilities(288, 3, 3, 73, 0, False), DOWN)
        self.assertEqual(possibilities(288, 11, 0, 73, 0, False), KEEP)
        self.assertEqual(possibilities(288, 12, 0, 73, 0, False), DOWN)
        self.assertEqual(possibilities(260, 10, 2, 65, 0, False), KEEP)
        self.assertEqual(possibilities(259, 11, 2, 66, 0, False), KEEP)
        self.assertEqual(possibilities(259, 11, 2, 66, 1, False), KEEP | DOWN)
        with self.assertRaises(ValueError):
            possibilities(288, 0, 2, 0, 0, False)
        with self.assertRaises(ValueError):
            clock([KEEP]*(DAY-1)+[ALL, UP])

    def test_every_completion_near_boundaries(self):
        count = 0
        for r in range(4):
            for n, low, very, high in product((259-r, 260-r, 260, 275, 288-r),
                                              (0, 1, 2, 3, 8, 9, 10, 11, 12), range(4),
                                              (0, 62, 64, 65, 66, 69, 70, 72, 73)):
                if very > low:
                    continue
                params = n, low, very, high, r
                direct = enumerate_endings(*params)
                self.assertEqual(possibilities(*params, False), direct)
                self.assertEqual(endings(*params), direct)
                self.assertEqual(possibilities(*params, True), KEEP)
                count += 5**r
        self.assertEqual(count, 210600)
