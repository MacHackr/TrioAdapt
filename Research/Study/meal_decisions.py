"""Reconstruct synthetic historical inputs and every TA-07 event from a completed trace.

No imports from the Python fitting code. Uses a quadratic solution of the synthetic
fasting equilibrium and evaluates the archived integer branch table directly.
"""
from functools import lru_cache
import json
import math
import re

from campaign import ROOT
from meal_forks import grid, rescue
from meal_memory import recover
from metrics import START, parse

SWIFT = ROOT / "Trio/Sources/APS/TrioAdapt"
GENERATED = SWIFT / "Generated"


@lru_cache(maxsize=1)
def forests():
    data = (GENERATED / "MealTrees.swift").read_text()
    raw = data.split('"""')
    if len(raw) != 3:
        raise ValueError("Malformed Swift archive")
    tables = json.loads(raw[1])
    if len(tables) != 2 or any(len(group) != 48 for group in tables):
        raise ValueError("Malformed forest")
    return tables


def nearest(x):
    if not math.isfinite(x) or x < 0:
        raise ValueError("Invalid grid quantity")
    return int(x) + int(x-int(x) >= .5)


def resting(kg, transport, disposal, production):
    """Solve (0.0064 - 0.0161·se·i)·(.066 + sd·i) = st·i·.16·g·sd·i."""
    st, sd, se = .00512*transport, .00082*disposal, .052*production
    a = sd*(.0161*se+st*.16*120/18.0156)
    b = .0161*se*.066-.0064*sd
    c = -.0064*.066
    plasma_insulin = -2*c/(b + math.sqrt(b*b-4*a*c))
    return plasma_insulin*.138*.12*kg*.06


@lru_cache(maxsize=None)
def ratio(subject):
    if 1 <= subject <= 10:
        source = (GENERATED / "VirtualAdults.swift").read_text()
        return int(re.search(rf"number: {subject}, carbRatio: (\d+),", source)[1])
    group = subject//100
    locations = {1: SWIFT/"Hovorka.swift", 2: GENERATED/"ForecastProfiles.swift",
                 3: GENERATED/"MealProfiles.swift", 9: SWIFT/"ForecastTraining.swift"}
    if group not in locations:
        raise ValueError("Unknown synthetic group")
    source = locations[group].read_text()
    match = re.search(rf"(?:Self|\.init)\({subject}, ([0-9., ]+)\)", source)
    if not match:
        raise ValueError("Unknown synthetic subject")
    p = tuple(map(float, match[1].split(", ")))
    if len(p) != 8:
        raise ValueError("Wrong number of synthetic parameters")
    nominal = nearest(20*resting(*p[:4])*p[-1])/20
    return nearest(450/(nominal*24*2.15))


def nominal(subject, row):
    grams = nearest(100*(ratio(subject)/row["scale"]))/100
    return min(300, nearest(20*(row["reported"]/grams)))


def predict(features, trees):
    sums = [0]*6
    for tree in trees:
        i = 0
        for depth in range(8):
            node = tree[i]
            if len(node) == 6:
                for k, amount in enumerate(node):
                    sums[k] += amount
                break
            which, bound, le, gt = node
            i = le if features[which] <= bound else gt
        else:
            raise ValueError("Missing terminal value at the depth limit")
    return sums


def decide(name, index, features):
    if name == "combined":
        return 0
    if name == "constant":
        return 1
    if name not in ("current", "memory") or type(index) is not int or index not in range(9):
        raise ValueError("Invalid forest choice")
    if features[0] == 0:
        return 0
    memory = name == "memory"
    sums = predict(features if memory else features[:3], forests()[int(memory)])
    w, p = (1, 3, 7)[index//3], (0, 2, 6)[index % 3]
    losses = [0] + [3*u + w*v + 144000*p*a
                    for a, (u, v) in enumerate(zip(sums[::2], sums[1::2]), start=1)]
    return losses.index(min(losses))


def choices(case, index, raw, evidence):
    rows = parse(raw)
    events = json.loads(evidence)
    announced = [row["step"] for row in rows if row["reported"] > 0]
    if (type(events) is not list or len(events) != len(announced)
            or any(type(e) is not list or len(e) != 3 or any(type(i) is not int for i in e) for e in events)
            or [e[0] for e in events] != announced):
        raise ValueError("Incorrect announcement evidence")
    by_step = {t: (ticks, level) for t, ticks, level in events}
    state = (0, -6)
    for r in rows:
        state = rescue(state, r["step"], r["cgm"], r["rescue"])
        if r["step"] not in by_step and r["meal"]:
            raise ValueError("Unannounced synthetic meal action")
    actions, counts, assessed = {}, [0]*4, [0]*4
    for t, features in recover(rows, actions):
        row = rows[t]
        ticks, level = by_step[t]
        if nominal(case.subject, row) != ticks:
            raise ValueError(f"{case.key} at {t}: nominal input disagrees with synthetic profile")
        expected = decide(case.arm, index, features)
        if expected != level or row["meal"] != grid(ticks, level)/20:
            raise ValueError(f"{case.key} at {t}: action, level or virtual receipt mismatch")
        actions[t] = expected
        counts[expected] += 1
        if t >= START:
            assessed[expected] += 1
    if list(actions) != announced:
        raise ValueError("Incomplete decision replay")
    return counts, assessed
