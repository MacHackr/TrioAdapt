from unittest import TestCase

from cadence import Observer, audit, paired
from metrics import DAY, LENGTH, START


def neutral():
    return [dict(step=i, cgm=120, plasma=120., scale=1., rescue=0., review="none", noise=0.,
                 peripheral=1., hepatic=1., absorption=1., grams=0., reported=0., factor=1.)
            for i in range(LENGTH)]


def stable(schedule):
    rows = neutral()
    for day in schedule:
        rows[START + day * DAY]["review"] = "stable"
    return rows


class CadenceTests(TestCase):
    def test_thresholds(self):
        day = neutral()[:DAY]
        initial = Observer()
        for row in day[:72]:
            row["cgm"] = 181
        self.assertEqual(initial.inspect(DAY, day)[1:], ("stable", "neither"))
        day[72]["cgm"] = 181
        self.assertEqual(initial.inspect(DAY, day)[1:], ("up", "up"))
        day[74]["cgm"] = day[75]["cgm"] = day[76]["cgm"] = 53
        self.assertEqual(initial.inspect(DAY, day)[1:], ("down", "down"))
        self.assertEqual(Observer(11, DAY-1).inspect(DAY, day)[1:], ("blocked", "down"))
        self.assertEqual(Observer(7).inspect(DAY, day)[1:], ("limit", "down"))
        for row in day[-29:]:
            row["cgm"] = None
        self.assertEqual(initial.inspect(DAY, day)[1:], ("inadequate", "unknown"))
        self.assertRaises(ValueError, initial.inspect, DAY, day[:-1])

    def test_all_steps_and_counterfactual(self):
        daily, reduced = stable(range(1, 6)), stable([2, 4])
        events, first = paired(reduced, daily)
        self.assertIsNone(first)
        self.assertEqual(sum(r["scheduled"] for r in events), 2)
        self.assertEqual(sum(r["actionable_skip"] for r in events), 0)
        before = START + DAY
        for seq in [daily, reduced]:
            for row in seq[START:before]:
                row["cgm"] = 195
        daily[before]["review"] = "up"
        for row in daily[before:]:
            row["scale"] = 1.1
        events, first = paired(reduced, daily)
        self.assertEqual(first, 24)
        self.assertEqual(events[0]["actionable_skip"], 1)
        self.assertEqual(events[0]["inspection"], "up")
        self.assertEqual(events[0]["actual"], "none")
        self.assertEqual(events[0]["next_tir"], 100)
        self.assertEqual(events[1]["inspection"], "stable")
        self.assertEqual(events[1]["actual"], "stable")
        self.assertTrue(all(r["scale"] == 1 for r in reduced))
        reduced[before-1]["factor"] = 1.01
        self.assertRaises(ValueError, paired, reduced, daily)

    def test_detect_mismatches(self):
        for tick, field, value in [(0, "noise", 1.), (120, "review", "up"), (START+1, "scale", .9),
                                   (START+3*DAY, "review", "stable"), (LENGTH-1, "factor", .9)]:
            with self.subTest(field=field):
                daily, reduced = stable(range(1, 6)), stable([2, 4])
                reduced[tick][field] = value
                self.assertRaises(ValueError, paired, reduced, daily)
        self.assertRaises(ValueError, audit, neutral()[:-1], "fixed")
        self.assertRaises(ValueError, audit, neutral(), "unknown")
