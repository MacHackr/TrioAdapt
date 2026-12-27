from unittest import TestCase

from metrics import DAY, LENGTH, NUMERIC, START
from return_replay import END, cases, derive, once, sha, split_pair


def pair(changes=None):
    columns = ["step", "cgm", "review", *NUMERIC]
    def make(changed):
        rows = [",".join(columns)]
        for t in range(LENGTH):
            row = dict.fromkeys(NUMERIC, 0)
            row.update(step=t, cgm=120, review="none", plasma=119, nadir=118, scale=1, factor=1,
                       uncertainty=.15, rate=1.2, total=.1)
            if START < t < END or (t >= END and not changed):
                row.update(factor=.95, uncertainty=.10)
            if changed and changes and t in changes:
                row.update(changes[t])
            rows.append(",".join(str(row[k]) for k in columns))
        return ("\n".join(rows)+"\n").encode()
    original = make(False)
    return original+make(True), sha(original)


class ReturnReplay(TestCase):
    def test_control(self):
        a, b, _, _ = split_pair(*pair({END: {"nadir": 108}, END+1: {"cgm": 118}}))
        self.assertEqual(len(b), 2304)
        self.assertEqual(a[:END], b[:END])
        self.assertNotEqual(a[END]["factor"], b[END]["factor"])
        self.assertEqual(b[END]["factor"], a[START]["factor"])

    def test_exact_history_and_current_sample(self):
        for t in (END-1, END):
            with self.assertRaises(ValueError):
                split_pair(*pair({t: {"cgm": 119}}))

    def test_later_stimulus(self):
        with self.assertRaises(ValueError):
            split_pair(*pair({END+DAY: {"grams": 12}}))

    def test_saved_uncertainty(self):
        with self.assertRaises(ValueError):
            split_pair(*pair({END: {"uncertainty": .14}}))

    def test_incomplete_or_wrong_hash(self):
        raw, digest = pair()
        for bad, checksum in ((raw, sha(raw)), (raw[:-1000], digest)):
            with self.assertRaises(ValueError):
                split_pair(bad, checksum)

    def test_source_controls(self):
        with self.assertRaises(ValueError):
            derive("not a controller", "")
        for text in ("abc", "aa"):
            with self.assertRaises(ValueError):
                once(text, "a" if text == "aa" else "d", "x")

    def test_design(self):
        self.assertEqual(END, 864)
        self.assertEqual([len(set(cases(p))) for p in ("primary", "transfer")], [96, 48])
        self.assertEqual({c.policy for c in cases("primary")}, {"fixed"})
        self.assertEqual({c.scenario for c in cases("transfer")}, {"stable", "pulseUp", "pulseDown"})
