"""TA-15 second calculation. Derive signs by bit masks and overlaps by sets, without Result or averaging code."""
from __future__ import annotations

from collections import Counter
from decimal import Decimal
from itertools import product

from metrics import Case

TOP = ("tir", "tbr70", "tbr54")
LEVELS = ("fixed", "standard")
Z = tuple(f"{p}_{z}" for p in LEVELS for z in TOP)
P = tuple(f"{p}_plasma_{z}" for p in LEVELS for z in TOP)
R = tuple(p + "_rescues" for p in LEVELS)
D = tuple(f"{p}_d{i}_{z}" for p in LEVELS for i in range(1, 7) for z in TOP)
EVENTS = ("up", "down", "pulseUp", "pulseDown", "stable")
DISPLAY = ("n", "edits", "reference_edits", "signal", "reference_signal") + Z + P + R
CATEGORIES = ("fewer_met", "fewer_missed", "both_zero", "same_positive", "more")


def exact_equal(a, b, where):
    if a != b:
        if isinstance(a, dict) and isinstance(b, dict):
            keys = sorted(k for k in a.keys() | b.keys() if k not in a or k not in b or a[k] != b[k])
            raise ValueError(f"{where}: disagreement in {keys[:5]}")
        raise ValueError(f"{where}: inconsistent evidence")


def slots(row, name):
    n = 288 if name.startswith("d") else 1728
    scaled = Decimal(str(row[name])) * n / 100
    integer = round(scaled)
    # This check only recovers the duration from the CSV representation of a percentage.
    if not (0 <= integer <= n and abs(scaled - integer) < Decimal("1e-8")):
        raise ValueError("Invalid reported duration")
    return 5 * integer


def clock(source, scenario):
    if scenario == "stable":
        return int(source["false_shift"] == 0)
    valid = source["response_h"] is not None and source["response_h"] <= 24
    if scenario in ("pulseUp", "pulseDown"):
        valid &= source["return_h"] is not None and source["return_h"] <= 24
    return int(valid)


def measured(source, method, reference, unit, scenario):
    one, two = {}, {}
    for p in LEVELS:
        one[p], two[p] = [source[Case(name, *unit, scenario, p)] for name in (method, reference)]
    first, second = one["fixed"], two["fixed"]
    result = dict(n=1, edits=int(one["standard"]["edits"]), reference_edits=int(two["standard"]["edits"]),
                  signal=clock(first, scenario), reference_signal=clock(second, scenario))
    for label in Z+P+R+D:
        p, key = label.split("_", 1)
        if key == "rescues":
            amount = int(one[p][key] - two[p][key])
        else:
            amount = slots(one[p], key) - slots(two[p], key)
        result[label] = amount
    for series in (one, two):
        for row in series.values():
            exact_equal(row["stimuli"], first["stimuli"], "exposure")
            exact_equal((row["coverage"], row["plasma_coverage"]), (100, 100), "coverage")
    return result, first["stimuli"]


def judge(rows, show_days=False):
    fields = (*DISPLAY, *D)
    totals = {k:sum(r[k] for r in rows) for k in fields}
    worse = better = 0
    for bit, field in enumerate((*Z, *P, *R, *D)):
        change = totals[field] * (-1 if field.endswith("_tir") else 1)
        if change > 0:
            worse |= 1 << bit
        if change < 0:
            better |= 1 << bit
    diff = totals["edits"] - totals["reference_edits"]
    zone = (worse & 63) == 0
    goal = diff < 0 and zone
    kind = ("fewer_met" if goal else "fewer_missed" if diff < 0 else "more" if diff > 0 else
            "both_zero" if totals["edits"] == 0 else "same_positive")
    values = {k:totals[k] for k in (fields if show_days else DISPLAY)}
    values.update(category=kind, change=diff, six=int(zone), goal=int(goal),
                  reverse=int(diff > 0 and (better & 63) == 0),
                  guarded=int(diff < 0 and (worse & 16383) == 0), daily=int(diff < 0 and worse == 0))
    return values


def index(records, keys):
    result = {tuple(r[k] for k in keys):r for r in records}
    exact_equal(len(records), len(result), "duplicate key")
    return result


def verdicts(cases, include, ids):
    totals = judge([cases[k] for k in include])
    accepted = {k for k in include if cases[k]["goal"]}
    events = {k for k in include if cases[k]["reference_edits"]}
    classified = Counter(cases[k]["category"] for k in include)
    people = {}
    for i in ids:
        repeated = {k for k in include if k[0] == i}
        main = judge([cases[v] for v in repeated])
        people[i] = dict(**main, successes=len(accepted & repeated), all_seeds=int(repeated <= accepted),
                         reference_active=len(events & repeated))
    means = {i for i in people if people[i]["goal"]}
    all_starts = {i for i in people if people[i]["all_seeds"]}
    classes = {name:{k for k in include if cases[k][name]} for name in ("signal", "reference_signal", "six",
                                                                          "guarded", "daily", "reverse")}
    counts = dict(**totals, **{k:classified[k] for k in CATEGORIES}, profiles=len(ids),
                  reference_active=len(events), signal_and_goal=len(accepted & classes["signal"]),
                  mean_profiles=len(means), all_profiles=len(all_starts))
    counts.update({k+"_cases":len(classes[k]) for k in ("six", "guarded", "daily", "reverse")})
    sets = dict(**classes, means=means, every=all_starts, active=events, goal=accepted,
                cohort=totals["goal"])
    return people, counts, sets


def overlap(up, down, units, ids):
    both = up["goal"] & down["goal"]
    result = dict(n=len(units), profiles=len(ids), up_and_down=len(both),
                  up_only=len(up["goal"] - down["goal"]), down_only=len(down["goal"] - up["goal"]),
                  neither=len(units - up["goal"] - down["goal"]), cohort=up["cohort"] * down["cohort"],
                  signal_and_goal_both=len(both & up["signal"] & down["signal"]))
    for key, name in (("means","mean_profiles"), ("every","all_profiles"), ("active","reference_active_both"),
                      ("reverse","reverse_both"), ("guarded","guarded_both"), ("daily","daily_both"),
                      ("signal","signal_both"), ("reference_signal","reference_signal_both")):
        result[name] = len(up[key] & down[key])
    return result


def audit(plan, units, data, pairs, output):
    keys = dict(cases=("method", "reference", "scenario", "subject", "seed"),
                profiles=("method", "reference", "group", "scenario", "subject"),
                summary=("method", "reference", "group", "scenario"),
                directions=("method", "reference", "group", "duration"))
    exact_equal(set(keys), set(output), "tables")
    actual = {name:index(output[name], labels) for name, labels in keys.items()}

    def check(name, row):
        position = tuple(row[k] for k in keys[name])
        item = actual[name].pop(position, None)
        exact_equal(row, item, f"{name} {position}")

    use = set(units)
    ids = {i for i, _ in units}
    exact_equal(len(use), len(units), "duplicate units")
    exact_equal(use, set(product(ids, {s for _,s in units})), "crossed design")
    groups = {plan:use}
    if plan == "offset":
        groups.update({"offset-low": {(i,9301) for i in ids}, "offset-high": {(i,9302) for i in ids}})
        exact_equal(groups["offset-low"] | groups["offset-high"], use, "initial conditions")
    for a, b in pairs:
        contrast = dict(plan=plan, method=a, reference=b)
        observation = {s:{} for s in EVENTS}
        for s, unit in product(EVENTS, units):
            values, inputs = measured(data, a, b, unit, s)
            record = judge([values], show_days=True)
            observation[s][unit] = record
            check("cases", dict(**contrast, scenario=s, subject=unit[0], seed=unit[1], stimuli=inputs, **record))
        for group, selected in groups.items():
            decisions = {}
            common = dict(**contrast, group=group)
            for s in EVENTS:
                people, counts, decisions[s] = verdicts(observation[s], selected, ids)
                for subject, values in people.items():
                    check("profiles", dict(**common, subject=subject, scenario=s, **values))
                check("summary", dict(**common, scenario=s, **counts))
            for duration, up, down in (("sustained","up","down"), ("pulse","pulseUp","pulseDown")):
                joint = overlap(decisions[up], decisions[down], selected, ids)
                check("directions", dict(**common, duration=duration, **joint))
    exact_equal(sum(len(rows) for rows in actual.values()), 0, "unplanned comparisons")
