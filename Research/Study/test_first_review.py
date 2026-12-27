import random
import unittest

from first_review import RULES, analysis, costs, exhaustive, first_day, reduced
from necessity import Branch, MASKS


def series(pairs):
    return tuple(pairs.get(i) for i in MASKS)


def branch(mask, possible=1, first=0, later=0):
    loss = [0]*25
    loss[7] = first
    loss[10] = later
    loss[0] = first+later
    return Branch(mask, possible, mask & possible, tuple(loss))


class FirstReview(unittest.TestCase):
    def test_no_change_opportunity(self):
        plans = [branch(0, possible=0)]
        a, b = first_day(plans, plans)
        x = costs(a, plans[0].loss, "daily")
        y = costs(b, plans[0].loss, "sensor")
        result = reduced(x, y, (0, 0))
        self.assertEqual([result[k].feasible for k in RULES], [1024, 256, 256, 512, 32])
        for k in RULES:
            self.assertEqual(result[k].cost, 0)
            self.assertEqual(result[k].fewer_both, 0)
        self.assertEqual(result["offer"].witness, (0, 1, 1))

    def test_unreachable_and_conflict_do_not_count_as_zero_cost(self):
        a, b = series({0: 0}), series({1: 1})
        r = analysis(a, series({}), (0, 2))
        self.assertEqual(r["firstStatus"], "unreachable")
        self.assertIsNone(r["shortMin"])
        self.assertIsNone(r["firstMin"])
        r = analysis(a, b, (1, 2))
        self.assertEqual(r["knownFewerPlans"], 1)
        self.assertEqual(r["firstStatus"], "incompatible")
        self.assertIsNone(r["firstExtra"])
        self.assertEqual(r["calendarStatus"], "incompatible")

    def test_delaying_a_choice_is_costly(self):
        a = series({0: 0, 1: 1, 3: 1})
        b = series({1: 1, 6: 2})
        r = analysis(a, b, (1, 2))
        self.assertEqual((r["longMin"], r["shortMin"]), (0, 1))
        self.assertEqual((r["firstStatus"], r["firstExtra"]), ("extra", 1))
        self.assertEqual((r["firstLong"], r["firstShort"]), (0, 6))
        self.assertEqual((r["calendarLong"], r["calendarShort"]), (1, 1))
        self.assertEqual((r["firstFewerPlans"], r["knownFewerPlans"]), (0, 1))

    def test_shared_first_choice_leaves_two_distinct_later_plans(self):
        a = series({2: 1, 9: 2})
        b = series({4: 1, 9: 2})
        r = analysis(a, b, (2, 2))
        self.assertEqual(r["firstStatus"], "attained")
        self.assertEqual((r["calendarStatus"], r["calendarExtra"]), ("extra", 2))
        self.assertEqual((r["skipFewerPlans"], r["offerFewerPlans"]), (1, 0))

    def test_disagreeing_histories_and_eligibility(self):
        a = [branch(0), branch(1, later=1)]
        b = [branch(0), branch(1, later=2)]
        first_day(a, b)
        for incomplete in ([branch(0)], a+a, [branch(0, possible=0)],
                           [branch(0), branch(1, first=1)]):
            with self.assertRaises(ValueError):
                first_day(a, incomplete)

    def test_reduced_and_exhaustive_enumeration(self):
        rng = random.Random(20261227)
        for _ in range(120):
            a, b = [tuple(rng.choice((0, 1, 2, 3, None)) for _ in MASKS) for _ in range(2)]
            target = rng.randrange(4), rng.randrange(4)
            self.assertEqual(reduced(a, b, target), exhaustive(a, b, target))
            self.assertEqual(analysis(a, b, target)["firstMin"], analysis(b, a, target[::-1])["firstMin"])

    def test_input_domain(self):
        z = (0,)*32
        for wrong in (z[:-1], z+(0,), (-1,)*32, (True,)*32, (4,)*32):
            with self.assertRaises(ValueError):
                reduced(z, wrong, (1, 0))
        for wrong in ((1,), (1, 4), (0, True)):
            with self.assertRaises(ValueError):
                reduced(z, z, wrong)
