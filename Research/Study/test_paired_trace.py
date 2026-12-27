from dataclasses import replace
from unittest import TestCase

from metrics import Case, DAY, LENGTH, START, score
from paired_trace import CELLS, HEADER, START_RETURN, Trace, common, fork, intervention, need


def example(scenario, policy):
    c = Case("regime", 401, 9301, scenario, policy)
    body = bytearray(HEADER)
    for t in range(LENGTH):
        review = "stable" if policy == "standard" and t > START and t % DAY == 0 else "none"
        z = need(scenario, t)
        value = 110 if t == START_RETURN + 3 and scenario == "pulseUp" else 105
        k = 1.05 if t >= START_RETURN + 5 and scenario == "pulseUp" else 1.0
        body.extend((f"{t},{value},104.0,103.0,{z},{z},1.0,0.0,0.0,0.0,{review},1.0,0.0,{k},0.0,"
                     "waiting,,,1.0,0.0,0.0,0.08333333333333333\n").encode())
    data = bytes(body)
    return c, data, score(c, data)


def altered(tr, tick, old, new):
    lines = tr.lines.copy()
    lines[tick] = lines[tick].replace(old, new)
    if lines[tick] == tr.lines[tick]:
        raise ValueError("Invalid fixture")
    return replace(tr, lines=lines)


class TwinIdentities(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.values = {k: Trace.load(*example(*k)) for k in CELLS}

    def test_exact_common_clock_and_hidden_change(self):
        traces = self.values
        result = common(traces)
        self.assertEqual(len(result["warmup"]), 64)
        up = traces["up", "fixed"]
        pulse = traces["pulseUp", "fixed"]
        difference = fork(up, pulse)
        self.assertEqual(difference["sensor"], 3)
        self.assertEqual(difference["factor"], 5)
        self.assertEqual(difference["decision"], 5)
        self.assertIsNone(difference["total"])
        for bad in (altered(pulse, START_RETURN-1, b"waiting", b"fallback"),
                    altered(pulse, START_RETURN, b"105,", b"106,")):
            self.assertRaises(ValueError, fork, up, bad)
        early = list(pulse.outputs)
        early[DAY+2] = (*early[DAY+2][:-1], 0.)
        self.assertRaises(ValueError, fork, up, replace(pulse, outputs=early))
        late = fork(traces["down", "standard"], traces["pulseDown", "standard"])
        self.assertIsNone(late["sensor"])
        self.assertIsNone(late["factor"])

    def test_partial_or_mismatched_tapes_are_never_valid(self):
        fewer = self.values.copy()
        del fewer["up", "fixed"]
        self.assertRaises(ValueError, common, fewer)
        key = ("up", "standard")
        t = self.values[key]
        for x in (replace(t, stimuli="0"*64), altered(t, 3, b"waiting", b"fallback"),
                  altered(t, START, b"waiting", b"fallback"), altered(t, START+1, b"waiting", b"fallback")):
            self.assertRaises(ValueError, common, {**self.values, key:x})
        c, data, row = example(*key)
        self.assertRaises(ValueError, Trace.load, c, data[:-1], row)
        self.assertRaises(ValueError, Trace.load, c, data, dict(row, rescues=1))
        self.assertRaises(ValueError, Trace.load, c, data, dict(row, tir=0))
        self.assertRaises(ValueError, Trace.load, replace(c, scenario="down"), data, row)

    def test_following_day_must_be_identical_without_an_edit(self):
        daily, fixed = self.values["pulseUp", "standard"], self.values["pulseUp", "fixed"]
        unchanged = intervention(daily, fixed)
        self.assertEqual(unchanged["changed"], 0)
        self.assertIsNone(unchanged["next_direction"])
        altered_early = altered(daily, START_RETURN+DAY-1, b"waiting", b"fallback")
        self.assertRaises(ValueError, intervention, altered_early, fixed)
        altered_later = altered(daily, START_RETURN+DAY, b"waiting", b"fallback")
        self.assertEqual(intervention(altered_later, fixed), unchanged)
        reviews = list(daily.reviews)
        reviews[DAY], reviews[3*DAY] = "up", "down"
        current = intervention(replace(daily, reviews=tuple(reviews)), fixed)
        self.assertEqual((current["changed"], current["next_day"], current["next_direction"]), (1, 3, "down"))
        reviews[2*DAY] = "down"
        self.assertRaises(ValueError, intervention, replace(daily, reviews=tuple(reviews)), fixed)
