"""Recheck the TA-13 sensor clock directly from the site's fixed-profile pairs."""
from __future__ import annotations

import argparse
import base64
import gzip
import json
from itertools import product
from math import isclose

from files import DEST, RESULTS, SCENARIOS, deliver, number, read, require, rows, sha

ARMS = ("adapt", "trio")
EVENTS = ("up", "down", "pulseUp", "pulseDown")
LIMITS = (5, 10, 20)
CHECKS = (24, 48, 72, 120)
PAIRS = tuple(f"{subject:03}/{seed}" for subject, seed in product(range(3, 11), range(4101, 4105)))
ROOT = RESULTS / "TA13"
STEPS = 1728


def rolling(distances, limit):
    """Integer rolling count. A qualifying window needs 58 of 72 readings."""
    require(limit in LIMITS and len(distances) >= 72 and
            all(type(d) is int and d >= 0 for d in distances), "Invalid distances")
    first = last = None
    good = failures = 0
    for end, d in enumerate(distances, 1):
        good += d <= limit
        if end > 72:
            good -= distances[end-73] <= limit
        if end >= 72:
            if good < 58:
                last = end
                failures += 1
            elif first is None:
                first = end
    n = len(distances)
    done = 0 if last is None else None if last == n else last+1
    return dict(limit=limit, ticks=n, windows=n-71, violations=failures, first_pass=first,
                last_miss=last, relapse=int(first is not None and last is not None and last > first),
                clean=int(not failures), permanent=done, unresolved=int(done is None),
                restricted=n if done is None else done,
                **{f"by{h}": int(done is not None and done <= h*12) for h in CHECKS})


def check_clock(row, distance, limit, start):
    record = rolling(distance, limit)
    record["begin"] = start
    for k, v in record.items():
        require(row[k] == (str(v) if v is not None else ""), "Discrepancy on "+k)
    require(isclose(number(row["absolute"]), sum(distance)/len(distance), abs_tol=1e-10)
            and number(row["peak"]) == max(distance), "Unmatched glucose distance")
    return [record[k] for k in ("first_pass", "permanent", "relapse")]


def pair_id(r):
    return f"{int(r['subject']):03}/{int(r['seed'])}"


def indexed(records, arm, sources=False):
    index = {}
    for r in records:
        if r["arm"] != arm or (r["policy"] != "fixed" if sources else r["level"] != "cgm"):
            continue
        key = pair_id(r), r["scenario"]
        if not sources:
            key += (int(r["limit"]),)
        require(key not in index, "Repeated evidence")
        index[key] = r
    domain = product(PAIRS, SCENARIOS) if sources else product(PAIRS, EVENTS, LIMITS)
    require(set(index) == set(domain), "Missing or unexpected simulations")
    return index


def curves(raw, original):
    items = json.loads(gzip.decompress(base64.b64decode(raw, validate=True)))
    require(isinstance(items, list) and len(items) == len(ARMS), "Wrong sensor pair")
    result = {}
    for arm, item in zip(ARMS, items, strict=True):
        require(item["sha256"] == original[arm]["sha256"], "Different source series")
        signal = item["cgm"]
        require(len(signal) == STEPS and all(type(x) is int and 39 <= x <= 400 for x in signal),
                "Missing sensor data or wrong clock")
        result[arm] = signal
    require(original["adapt"]["stimuli"] == original["trio"]["stimuli"], "Unpaired input histories")
    return result


def compare(data, row, ticks):
    times = [[a[1] if a[1] is not None else ticks for a in data[arm]] for arm in ARMS]
    require(all(len(t) == 32 for t in times), "Incomplete recovery group")
    a, b = [sum(t)/(12*32) for t in times]
    require(row["cohort"] == "primary" and row["pairs"] == "32" and row["profiles"] == "8",
            "Changed study group")
    for key, value in (("left", a), ("right", b), ("difference", a-b)):
        require(isclose(number(row[key]),value,abs_tol=1e-9), "Unmatched restricted mean")
    for name, sign in (("lower",-1), ("equal",0), ("higher",1)):
        require(sum((x > y)-(x < y) == sign for x,y in zip(*times, strict=True)) == int(row[name]),
                "Unmatched paired outcomes")
    low, high = map(number,(row["lo"],row["hi"]))
    require(-ticks/12 <= low <= high <= ticks/12, "Invalid interval")
    return [low, high]


def build():
    raw = read(DEST/"primary.js").decode("ascii")
    header = "window.curves_primary = "
    require(raw.startswith(header) and raw.endswith(";\n"), "Unrecognized data format")
    data = json.loads(raw[len(header):-2])
    require(data["plan"] == "primary" and data["arm"] == "adapt" and data["pairs"] == 320 and
            data["receipt"] == sha(read(RESULTS/"TA24/primary.json")) and
            set(data["cases"]) == set(PAIRS), "Wrong primary series")
    sources, evidence = {}, {}
    for arm, group in zip(ARMS, ("controllers", "trio"), strict=True):
        stem = "primary-"+group+"-"
        sources[arm] = indexed(rows(ROOT/"Measurements"/(stem+"sources.csv")), arm, True)
        evidence[arm] = indexed(rows(ROOT/"Measurements"/(stem+"distances.csv")), arm)
    result = {e: {lim: {a: [] for a in ARMS} for lim in LIMITS} for e in EVENTS}
    for key in PAIRS:
        record = {event: curves(data["cases"][key][event+"-fixed"],
                                {a: sources[a][key,event] for a in ARMS}) for event in SCENARIOS}
        for event, arm in product(EVENTS, ARMS):
            start = 288 if event.startswith("pulse") else 0
            reference = sources[arm][key,"stable"]
            require(all(sources[arm][key,event][k] == reference[k] for k in ("invariant","warmup")),
                    "Mismatched constant-demand control")
            diffs = [abs(a-b) for a,b in zip(record[event][arm][start:], record["stable"][arm][start:], strict=True)]
            for lim in LIMITS:
                clock = check_clock(evidence[arm][key,event,lim], diffs, lim, start)
                result[event][lim][arm].append(clock)
    entries = [r for r in rows(ROOT/"Analysis/primary-trio-effects.csv") if
               (r["left_arm"],r["right_arm"],r["endpoint"],r["metric"]) ==
               ("adapt","trio","distance","restricted_h") and r["window"].startswith("cgm_")]
    tests = {(r["scenario"],int(r["window"][4:])):r for r in entries}
    require(len(entries) == len(tests) == 12, "Incomplete summary")
    for (event,lim), r in tests.items():
        group = result[event][lim]
        group["bounds"] = compare(group, r, 1440 if event.startswith("pulse") else STEPS)
    return dict(pairs=PAIRS, clocks=result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    deliver("recovery.js", "TrioRecovery", build(), write=args.write)
