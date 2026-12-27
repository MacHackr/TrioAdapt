"""Audit pre-action information, all 60 outcomes and the scheduled continuation in each development fork."""
from hashlib import sha256
from itertools import product
import json
from math import isfinite

from meal_memory import FEATURES, recover
from metrics import Case, HOUR, LENGTH, parse

SUBJECTS = (1, 2, 901, 902, 903, 904)
SEEDS = range(9031, 9055)
SCENARIOS = ("up", "down", "stable", "pulseUp", "pulseDown", "briefUp", "briefDown", "reverse",
             "rampUp", "rampDown", "bias", "compression", "gap", "unannounced")
HORIZON = HOUR*5
MASK = (1 << 64) - 1
ZONES = ("outside", "low", "very_low", "very_high")
OUTCOMES = ("valid", *ZONES, *("model_" + k for k in ZONES), "rescues")
FIELDS = ("subject", "seed", "scenario", "step", "chosen", "nominal_ticks", *FEATURES,
          *(f"a{level}_{k}" for level in range(4) for k in OUTCOMES))


def matrix(seeds=SEEDS):
    return [Case("forks", n, seed, scenario, "fixed", "development")
            for n, seed, scenario in product(SUBJECTS, seeds, SCENARIOS)]


def action(subject, seed, step):
    if subject not in SUBJECTS or seed not in SEEDS or not 0 <= step < LENGTH:
        raise ValueError("Outside the development matrix")
    group = (seed-9031) % 4
    if group < 2:
        return group
    key = seed ^ ((subject*0xD1B54A32D192ED03) & MASK) ^ 0xA0761D6478BD642F
    z = (key + 0x9E3779B97F4A7C15*(step+1)) & MASK
    z = ((z ^ (z >> 30))*0xBF58476D1CE4E5B9) & MASK
    z = ((z ^ (z >> 27))*0x94D049BB133111EB) & MASK
    z ^= z >> 31
    return z % 4 if group == 2 else max(0, z % 6 - 2)


def grid(ticks, level):
    if type(ticks) is not int or not 0 < ticks <= 300 or level not in range(4):
        raise ValueError("Invalid input on simulation grid")
    return (ticks*(8-level)+4)//8


def rescue(state, step, g, reported):
    streak, last = state
    streak = streak+1 if g is not None and g < 65 else 0
    triggered = streak > 1 and step-last >= 6
    if reported != (15 if triggered else 0):
        raise ValueError(f"Incorrect simulated rescue at step {step}")
    return (0, step) if triggered else (streak, last)


def zones(data):
    return [sum(x < 70 or x > 180 for x in data), sum(x < 70 for x in data),
            sum(x < 54 for x in data), sum(x > 250 for x in data)]


def outcome(state, branch, t, ticks, level, rows, factual):
    if (set(branch) != {"level", "mealTicks", "cgm", "plasma", "rescue"} or branch["level"] != level
            or branch["mealTicks"] != grid(ticks, level)
            or any(len(branch[k]) != HORIZON for k in ("cgm", "plasma", "rescue"))):
        raise ValueError("Malformed branch")
    data = zip(branch["cgm"], branch["plasma"], branch["rescue"], strict=True)
    for i, (g, p, r) in enumerate(data, t+1):
        reference = rows[i]
        if (type(p) not in (int, float) or not isfinite(p) or p <= 0
                or (g is None) != (reference["cgm"] is None)
                or g is not None and (type(g) is not int or not 39 <= g <= 400)):
            raise ValueError("Invalid or unpaired observations")
        state = rescue(state, i, g, r)
        if factual and (g, p, r) != (reference["cgm"], reference["plasma"], reference["rescue"]):
            raise ValueError(f"Factual trajectory mismatch at step {i}")
    observed = [x for x in branch["cgm"] if x is not None]
    return [len(observed), *zones(observed), *zones(branch["plasma"]), sum(x > 0 for x in branch["rescue"])]


def audit(case, raw, evidence):
    header = dict(subject=case.subject, seed=case.seed, scenario=case.scenario)
    data = json.loads(evidence)
    if set(data) != {*header, "events"} or any(data[k] != v for k, v in header.items()):
        raise ValueError("Unpaired source")
    rows = parse(raw)
    choices = {t: action(case.subject, case.seed, t) for t, r in enumerate(rows) if r["reported"] > 0}
    expected = 18 if case.scenario == "unannounced" else 24
    if len(choices) != expected or len(data["events"]) != expected:
        raise ValueError("Unexpected number of announcements")
    states = {}
    state = (0, -6)
    for t, row in enumerate(rows):
        if row["review"] != "none" or (row["meal"] > 0) != (t in choices):
            raise ValueError("Unexpected review or unannounced meal input")
        state = rescue(state, t, row["cgm"], row["rescue"])
        if t in choices:
            states[t] = state
    records = []
    late = []
    for (t, features), item in zip(recover(rows, choices), data["events"], strict=True):
        if (set(item) != {"step", "chosen", "nominalTicks", "features", "outcomes"}
                or item["step"] != t or item["chosen"] != choices[t] or features != item["features"]
                or not all(type(v) is int for v in item["features"])):
            raise ValueError(f"Information mismatch at step {t}")
        ticks = item["nominalTicks"]
        if abs(rows[t]["meal"]*20 - grid(ticks, choices[t])) > 1e-8:
            raise ValueError("Incorrect comparison action")
        if t + HORIZON >= LENGTH:
            if item["outcomes"]:
                raise ValueError("Incomplete outcome cannot be used")
            late.append(t)
            continue
        if len(item["outcomes"]) != 4:
            raise ValueError("Incomplete action set")
        values = [case.subject, case.seed, case.scenario, t, choices[t], ticks, *features]
        for level, branch in enumerate(item["outcomes"]):
            values += outcome(states[t], branch, t, ticks, level, rows, level == choices[t])
        records.append(dict(zip(FIELDS, values, strict=True)))
    if not records or len(records) + len(late) != expected:
        raise ValueError("No complete episodes")
    metadata = dict(**header, source_sha256=sha256(raw).hexdigest(),
                    evidence_sha256=sha256(evidence).hexdigest(), complete=len(records),
                    incomplete=len(late), excluded_steps="|".join(map(str, late)))
    return metadata, records
