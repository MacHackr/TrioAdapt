"""TA-08. Independently reconstruct observations, hour eligibility, recovery and update opportunities."""
from __future__ import annotations

from collections import Counter, deque
from functools import lru_cache
from hashlib import sha256
from itertools import product
import json
from statistics import median

from campaign import cases
from meal_forks import rescue
from metrics import DAY, HOUR, LENGTH, START, parse, timing
from prefix import HEADER
from sensor import PLANS, start_clock

MODES = ("restart", "join", "whole", "partial")
SINGLES = {"once5": 1, "once90": 18, "once115": 23, "once120": 24, "once240": 48}
SCHEDULES = ("clean", "pair", "block", "split", "random", "shifted", "hourly", "dense", *SINGLES)
CELLS = tuple(product(SCHEDULES, MODES))
MASK = 2**64-1
DRIVE = ("peripheral", "hepatic", "absorption", "grams", "reported", "noise")
OBSERVED = ("cgm", "plasma", "rescue", "factor")
DURATION = LENGTH - START


def sources(plan):
    if plan not in PLANS:
        raise ValueError(f"Unknown matrix {plan}")
    return [c for c in cases(plan, ["combined"]) if plan == "validation" or c.policy == "fixed"]


def draw(subject, seed):
    state = (seed ^ (subject*0xD1B54A32D192ED03) ^ 0x8CB92BA72F3D8DD7) & MASK
    while True:
        state = (state + 0x9E3779B97F4A7C15) & MASK
        z = ((state ^ (state >> 30))*0xBF58476D1CE4E5B9) & MASK
        z = ((z ^ (z >> 27))*0x94D049BB133111EB) & MASK
        yield (z ^ (z >> 31)) % DAY


@lru_cache(maxsize=1024)
def missing(pattern, subject, seed, clock):
    if pattern not in SCHEDULES or not 0 <= clock < DAY:
        raise ValueError("Invalid gap schedule")
    if pattern == "clean":
        return frozenset()
    if pattern in SINGLES:
        onset = START + 36
        return frozenset(range(onset, onset + SINGLES[pattern]))
    if pattern == "random":
        generator = draw(subject, seed)
        gaps = set()
        for start in range(START, LENGTH, DAY):
            positions = set()
            while len(positions) < 6:
                positions.add(next(generator))
            gaps.update(start+k for k in positions)
        return frozenset(gaps)
    slots = {
        "pair": (25, 26, 27, 169, 170, 171),
        "shifted": (31, 32, 33, 175, 176, 177),
        "block": range(25, 31),
        "split": range(25, DAY, 48),
        "hourly": range(1, DAY, 12),
        "dense": range(1, DAY, 6),
    }[pattern]
    return frozenset(start+(slot-clock) % DAY for start in range(START, LENGTH, DAY) for slot in slots)


def reproduce_events(rows, mode):
    """Emit 0=no block, 1=integrated, 2=estimated, 3=discarded, 4=expired, 5=long loss.

    Simulate the event calendar only. The insulin/carbohydrate delay model,
    hidden physiology and actual estimator outputs cannot affect this calculation.
    """
    if mode not in MODES:
        raise ValueError("Invalid continuity policy")
    valid = lost = repeat = 0
    last = scale = None
    active = interrupted = rebuilding = False
    elapsed = accepted = age = 0
    hours = deque(maxlen=24)
    history = []
    for row in rows:
        event = 0
        reading = row["cgm"]
        edit = scale is not None and row["scale"] != scale
        scale = row["scale"]
        repeat = repeat+1 if reading is not None and reading == last else 0
        reject = (reading is None or repeat >= 8 or
                  (last is not None and abs(reading-last) > 44))
        last = reading
        valid = 0 if reject else valid+1
        lost = lost+1 if reject else 0
        if edit:
            active = interrupted = rebuilding = False
            elapsed = accepted = age = 0
            hours.clear()
        if valid < 3 and (lost >= 24 or mode == "restart" or not active
                          or (reading is not None and not (valid > 0 and rebuilding))):
            active = interrupted = rebuilding = False
            elapsed = accepted = age = 0
            hours.clear()
            event = 5 if lost >= 24 else 0
        elif valid == 3 and not rebuilding:
            pass
        else:
            good = valid >= 4
            if good:
                active = True
                rebuilding = False
            else:
                rebuilding = interrupted = True
            age += 1
            if not good and mode == "join":
                elapsed = accepted = 0
            else:
                elapsed += 1
                accepted += int(good)
            if elapsed == HOUR and good and accepted >= (8 if mode == "partial" else 12):
                hours.append(accepted)
                eligible = sum(hours) >= 144 and sum(list(hours)[-3:]) >= 24
                event = 2 if eligible else 1
                elapsed = accepted = age = 0
            elif interrupted and age >= 72:
                active = interrupted = rebuilding = False
                elapsed = accepted = age = 0
                hours.clear()
                event = 4
            elif elapsed == HOUR:
                hours.append(0)
                elapsed = accepted = 0
                event = 3
        history.append(event)
    return history


def history(rows, events, missing_steps, mode):
    if len(events) != LENGTH or any(type(e) is not int or not 0 <= e <= 5 for e in events):
        raise ValueError("Incomplete or corrupt hour markers")
    expected = reproduce_events(rows, mode)
    if events != expected:
        first = next(i for i, t in enumerate(zip(events, expected)) if t[0] != t[1])
        raise ValueError(f"Hour status differs at step {first}: {events[first]} vs expected {expected[first]}")
    state = (0, -6)
    changes, updates, resets = [], [], []
    start = min(missing_steps, default=START)
    for i, r in enumerate(rows):
        if (r["cgm"] is None) != (i in missing_steps):
            raise ValueError(f"Different planned outage at {i}")
        state = rescue(state, i, r["cgm"], r["rescue"])
        if not .65 <= r["factor"] <= 1.45:
            raise ValueError("Estimate outside synthetic range")
        if events[i] == 2 and r["cgm"] is None:
            raise ValueError("Unobserved update")
        edit = i > 0 and rows[i-1]["scale"] != r["scale"]
        if (edit or events[i] in (4, 5)) and r["factor"] != 1:
            raise ValueError("Residual estimate after a required reset")
        if i and r["factor"] != rows[i-1]["factor"]:
            if not edit and events[i] not in (2, 4, 5):
                raise ValueError("Estimate changed during an unavailable interval")
            if i >= start:
                changes.append(i)
        if i >= start and events[i] == 2:
            updates.append(i)
        if i >= start and events[i] == 5 and events[i-1] != 5:
            resets.append(i)
    counts = Counter(events[start:])
    return dict(first_missing=min(missing_steps)-START if missing_steps else None,
                eligible_hours=counts[1]+counts[2], updates=counts[2], factor_changes=len(changes),
                empty_hours=counts[3], expired=counts[4], long_resets=len(resets),
                first_update_h=(updates[0]-start)/HOUR if updates else None,
                last_update_h=(updates[-1]-start)/HOUR if updates else None,
                no_update_after=int(not updates), frozen_after=int(not changes),
                clock_sha256=sha256(bytes(events)).hexdigest())


def burden(rows):
    observed = [r["cgm"] for r in rows if r["cgm"] is not None]
    plasma = [r["plasma"] for r in rows]
    day_two = rows[DAY:2*DAY]
    seen_two = [r["cgm"] for r in day_two if r["cgm"] is not None]
    def counts(values, prefix):
        return {prefix+"n": len(values), prefix+"in": sum(70 <= x <= 180 for x in values),
                prefix+"low": sum(x < 70 for x in values), prefix+"very": sum(x < 54 for x in values)}
    return {**counts(observed, "sensor_"), **counts(plasma, "model_"), **counts(seen_two, "d2_"),
            "missing_low": sum(r["plasma"] < 70 and r["cgm"] is None for r in rows),
            "missing_very": sum(r["plasma"] < 54 and r["cgm"] is None for r in rows),
            "nadir": min(r["nadir"] for r in rows),
            "rescues": sum(r["rescue"] > 0 for r in rows), "waiting": sum(r["state"] == "waiting" for r in rows),
            "edits": sum(r["review"] in ("up", "down") for r in rows),
            "prevented": sum(r["review"] in ("limit", "blocked") for r in rows),
            "reviews": sum(r["review"] != "none" for r in rows)}


def digest(raw):
    return sha256(raw).hexdigest()


def split(raw):
    parts = raw.split(HEADER)
    if parts[0] or len(parts) != len(CELLS)+1 or any(part.count(b"\n") != LENGTH for part in parts[1:]):
        raise ValueError("Incomplete eight-day traces")
    return [HEADER + part for part in parts[1:]]


def interrupted_reference(rows, prior):
    if (prior["fault"], prior["route"]) != ("gap15", "11"):
        raise ValueError("The reference must be the shared 15-minute loss route")
    for key in OBSERVED:
        field = "sensor" if key == "cgm" else key
        if [r[key] for r in rows] != prior[field]:
            raise ValueError(f"{field} differs from TA-06b")
    if prior["rescueSensor"] != prior["sensor"]:
        raise ValueError("Unpaired archived sensor")


def audit(case, raw, evidence, reference, prior=None):
    item = json.loads(evidence)
    traces = item.pop("traces")
    clock = start_clock(case)
    if item != dict(subject=case.subject, seed=case.seed, scenario=case.scenario, policy=case.policy, clock=clock):
        raise ValueError("Incorrect source case")
    if (case.policy == "fixed") != (prior is not None):
        raise ValueError("All fixed-profile repetitions must match TA-06b")
    series, drive, ordinary, baseline, first = [], None, None, None, None
    for (pattern, mode), blob, diagnostics in zip(CELLS, split(raw), traces, strict=True):
        events = diagnostics.pop("events")
        if diagnostics != {"mode": mode, "pattern": pattern}:
            raise ValueError("Unexpected order of trials")
        if pattern == "clean" and digest(blob) != reference["sha256"]:
            raise ValueError("Intact measurement differs from frozen TA-04 combination")
        if mode == "restart":
            baseline = blob
        elif pattern in ("once120", "once240") and baseline != blob:
            raise ValueError("Long outage failed to reset prior")
        rows = parse(blob)
        gaps = missing(pattern, case.subject, case.seed, clock)
        if drive is None:
            ordinary = rows
            drive = [tuple(r[k] for k in DRIVE) for r in rows]
            stimuli = digest("".join(repr(d+(False,)) for d in drive).encode())
            if stimuli != reference["stimuli"]:
                raise ValueError("Ordinary stimulus digest differs")
        elif any(tuple(r[k] for k in DRIVE) != d for r, d in zip(rows, drive, strict=True)):
            raise ValueError("Exogenous inputs differ between masks")
        onset = min(gaps, default=LENGTH)
        if rows[:onset] != ordinary[:onset] or (gaps and rows[onset]["plasma"] != ordinary[onset]["plasma"]):
            raise ValueError("Earlier influence of a future interruption")
        if pattern == "pair" and mode == "restart" and prior is not None:
            interrupted_reference(rows, prior)
        audit_clock = history(rows, events, gaps, mode)
        counts = burden(rows[START:])
        if (counts["reviews"] != (0 if case.policy == "fixed" else 5) or counts["edits"] > 3
                or counts["sensor_n"] != DURATION-len(gaps)):
            raise ValueError("Invalid review or measurement counts")
        pre = median(r["factor"] for r in rows[START-DAY:START])
        times = timing(case.scenario, [r["factor"] for r in rows[START:]], pre)
        if first is None:
            first = pre
        if pre != first:
            raise ValueError("Different pre-perturbation anchor")
        series.append(dict(subject=case.subject, seed=case.seed, scenario=case.scenario, policy=case.policy,
                           pattern=pattern, mode=mode, sha256=digest(blob), drive=stimuli,
                           **counts, **times, **audit_clock))
    return series
