from copy import deepcopy
from math import exp
from random import Random
from unittest import TestCase

from band_check import (CARRY, GAIN, IMPULSE, INFLUENCE, PASS, REVERSION, TAPE, Memory,
                        checked, input_code, replay, verify_search)
from band_math import Audit
from metrics import Case, LENGTH


def fixture():
    task = Case("onlineBand", 1, 101, "stable", "fixed")
    profile = dict(hourly=1.3, start=0, scale=1, sensitivity=46)
    rows, proposals = [], []
    audit = Audit(task.arm)
    for i in range(LENGTH):
        rows.append(dict(step=i, scale=1, reported=0, rescue=0, cgm=120+i%2,
                         state="waiting" if i < 2 else "guarded", temp="" if i < 2 else "0.0",
                         minutes="" if i < 2 else "30", rate=1.3 if i < 2 else 0,
                         total=1.3/12 if i < 2 else 0, micro=0, meal=0, factor=1))
        proposals.append(-2 if i < 2 else 0)
        audit.feed(120+i%2)
    choices = dict(noSignal=2, protected=LENGTH-2, noProposal=0, shortHistory=0, unordered=0,
                   smaller=0, unchanged=0, larger=0, low=0, pending=0, edges=0)
    return task, rows, dict(profiles=[profile], proposals=proposals,
                            report=dict(forecast=audit.report(), choices=choices))


class Checks(TestCase):
    def test_closed_form_impulse_and_receipts(self):
        memory = Memory(0., 0., 0.)
        x = 0.
        for i in range(30):
            prior = memory.a+memory.b+memory.c
            added = 1/12 if i < 6 else 0
            memory.advance(added)
            flux = prior+added-(memory.a+memory.b+memory.c)
            x = x*exp(-5/REVERSION) + flux
            if i in (11, 29):
                self.assertAlmostEqual(IMPULSE[0 if i == 11 else 1], x, places=14)
        steady = Memory.initial(1.25)
        for _ in range(960):
            steady.advance(1.25/12)
        self.assertAlmostEqual(steady.a+steady.b+steady.c, CARRY*1.25/12)
        self.assertGreater(PASS, 0)

    def test_convex_test_accepts_exactly_the_grid_minimum(self):
        random = Random(20261227)
        kinds = set()
        for _ in range(350):
            p = dict(hourly=random.randint(7, 30)/20, sensitivity=random.uniform(22, 68))
            factor = random.uniform(.7, 1.4)
            y = random.choice([114, 115, 150])
            pending = random.choice([0, 5.99, 6, 6.01])
            top = min(80, 3*round(20*p["hourly"]))
            original = random.randint(1, top)
            pair = [(*sorted(random.uniform(58, 244) for _ in range(3)), 24) for _ in range(2)]
            scale = p["sensitivity"]*GAIN/(1+INFLUENCE*(factor-1))
            candidates = []
            for index in range(top+1):
                shifts = [(index-original)/20*imp*scale for imp in IMPULSE]
                if max(map(abs, shifts)) > 6:
                    continue
                if index > original:
                    if y < 115 or pending > 6:
                        continue
                    if any(l-d < 90 or m-d < 114 for (l, m, _, _), d in zip(pair, shifts, strict=True)):
                        continue
                score = sum(2*d*d + 3*max(0, 84-(l-d))**2 + max(0, u-d-172)**2 + (m-d-125)**2/8
                            for (l, m, u, _), d in zip(pair, shifts, strict=True))
                candidates.append((score, int(index != original), index))
            answer = min(candidates)[2]
            kinds.add((answer > original)-(answer < original))
            for q in range(top+1):
                if q == answer:
                    verify_search(pair, y, pending, p, factor, original, q)
                else:
                    with self.assertRaises(ValueError):
                        verify_search(pair, y, pending, p, factor, original, q)
        self.assertEqual(kinds, {-1, 0, 1})

    def test_signal_tape_and_mismatches(self):
        task, rows, proof = fixture()
        result, packed = checked(task, rows, proof)
        self.assertEqual(len(packed), LENGTH*2)
        self.assertEqual(replay(task.arm, packed), result["forecast"])
        for bad in (packed[:-1], bytes([255, 255])+packed[2:],
                    TAPE.pack(1024, *([120]*(LENGTH-1))), TAPE.pack(38, *([120]*(LENGTH-1)))):
            with self.assertRaises(ValueError):
                replay(task.arm, bad)
        with self.assertRaises(ValueError):
            input_code(401, False, False)

    def test_tampering_with_protection_counters_or_receipts(self):
        task, rows, proof = fixture()
        for key, value in [("temp", "0.05"), ("micro", 0.1), ("scale", 1.1), ("state", "unlisted")]:
            changed = list(rows)
            changed[25] = {**rows[25], key: value}
            with self.assertRaises(ValueError):
                checked(task, changed, proof)
        for key in ["noSignal", "protected", "smaller"]:
            fake = deepcopy(proof)
            fake["report"]["choices"][key] += 1
            with self.assertRaises(ValueError):
                checked(task, rows, fake)
        changed = deepcopy(proof)
        changed["proposals"][17] = 1
        with self.assertRaises(ValueError):
            checked(task, rows, changed)
        with self.assertRaises(ValueError):
            checked(task, rows[:-1], proof)
