"""TA-10b. Paired 172-hour summaries and full-precision selection. No arm may inspect another."""
from __future__ import annotations

from collections import defaultdict
from fractions import Fraction
from itertools import product
from math import exp, isclose, isfinite
from pathlib import Path

from campaign import ROOT
from metrics import HOUR, LENGTH
from regime_audit import SUBJECTS, design

HERE = Path(__file__).parent
OUTPUT = ROOT / "Research/Results/TA10/Feedback"
START = 20*HOUR
SIZE = LENGTH - START
MEALS = ("common", "memory")
POLICIES = ("fixed", "standard")
FAMILIES = ("simglucose", "hovorka")
CELLS = tuple(product(MEALS, POLICIES))
GROUPS = tuple(product(FAMILIES, MEALS, POLICIES))
FIELDS = ("subject", "seed", "arm", "index", "meal", "review", "observed", "sensorIn", "sensorLow",
          "sensorVeryLow", "plasmaIn", "plasmaLow", "plasmaVeryLow", "rescues", "edits", "blocked",
          "minSensor", "minNadir", "reductions")
ARMS = (("control", -1), *(("joint", i) for i in range(36)))
GLUCOSE = ("sensorIn", "sensorLow", "sensorVeryLow", "plasmaIn", "plasmaLow", "plasmaVeryLow")
ENDPOINTS = (*GLUCOSE, "rescues", "edits", "blocked", "reductions")


def histories(group):
    seeds = {"pilot": (9992, 10000), "search": (10576, 10640), "test": (10640, 10704)}
    return [(s, seed) for seed in range(*seeds[group]) for s in SUBJECTS]


def parameters(index):
    options = product((0., .5, 1.), (0., .35), (.62, .92, 1.22), (.84, 1.14))
    if type(index) != int or not 0 <= index < 36:
        raise ValueError("Invalid response index")
    return dict(zip(("baseline", "caution", "rise", "fall"), list(options)[index], strict=True))


def validate_row(r, fields):
    if (set(r) != set(FIELDS) or tuple(r[k] for k in FIELDS[:6]) != fields or
            any(type(r[k]) != int for k in FIELDS if k not in ("arm", "meal", "review", "minNadir"))):
        raise ValueError(f"{fields}: wrong summary fields, case, order or response")
    if not (0 < r["observed"] <= SIZE and 39 <= r["minSensor"] <= 400 and
            isfinite(r["minNadir"]) and r["minNadir"] > 0):
        raise ValueError(f"{fields}: invalid exposure denominator or minimum")
    for mode, count in (("sensor", r["observed"]), ("plasma", SIZE)):
        if not (0 <= r[mode+"VeryLow"] <= r[mode+"Low"] <= count and
                0 <= r[mode+"In"] <= count-r[mode+"Low"]):
            raise ValueError(f"{fields}: invalid glucose totals")
    if any((r["minSensor"] < g) != bool(r[k]) for g, k in ((70, "sensorLow"), (54, "sensorVeryLow"))):
        raise ValueError(f"{fields}: inconsistent sensor minimum")
    if not (0 <= r["rescues"] <= SIZE//6 and 0 <= r["reductions"] <= 24 and
            0 <= r["edits"] <= 3 and 0 <= r["blocked"] <= 5-r["edits"]):
        raise ValueError(f"{fields}: invalid event counts")
    if ((r["review"] == "fixed" and (r["edits"] or r["blocked"])) or
            (r["meal"] == "common" and r["reductions"])):
        raise ValueError(f"{fields}: unexpected intervention")


def validate(subject, seed, document, variants=ARMS):
    d = design(subject, seed)
    if set(document) != {"design", "profiles", "rows"} or document["design"] != d:
        raise ValueError("Different randomized history")
    for tenths, row in zip(range(7, 14), document["profiles"], strict=True):
        if (set(row) != {"tenths", "hourly", "sensitivity", "gramsPerUnit", "scale"} or row["tenths"] != tenths
                or not isclose(row["scale"], tenths/10 * exp(d["profileOffset"]/1000), abs_tol=1e-12)
                or not all(isfinite(x) and x > 0 for x in row.values()) or row["hourly"] > 4):
            raise ValueError("Unverified synthetic profile levels")
    rows = document["rows"]
    for row, ((meal, policy), (arm, index)) in zip(rows, product(CELLS, variants), strict=True):
        fields = subject, seed, arm, index, meal, policy
        validate_row(row, fields)
    if len({r["observed"] for r in rows}) != 1:
        raise ValueError("Unpaired measurement coverage")
    return [{k: row[k] for k in FIELDS} for row in rows]


def differences(new, base):
    if (any(new[k] != base[k] for k in ("subject", "seed", "meal", "review", "observed")) or
            (base["arm"], base["index"]) != ("control", -1)):
        raise ValueError("Unpaired comparison")
    values = {}
    for key in ENDPOINTS:
        diff = new[key]-base[key]
        if key in GLUCOSE:
            values[key] = Fraction(100*diff, new["observed"] if key.startswith("sensor") else SIZE)
        else:
            values[key] = Fraction(diff)
    return values


def group_id(r):
    return ("simglucose" if r["subject"] <= 2 else "hovorka", r["meal"], r["review"])


def contrasts(rows, group, variants=ARMS):
    expected = ((s, seed, arm, idx, meal, policy) for s, seed in histories(group)
                for meal, policy in CELLS for arm, idx in variants)
    pairs = defaultdict(list)
    base = None
    for row, fields in zip(rows, expected, strict=True):
        validate_row(row, fields)
        if row["arm"] == "control":
            base = row
        else:
            pairs[(row["arm"], row["index"], group_id(row))].append(differences(row, base))
    return {key: {k: sum(row[k] for row in source)/len(source) for k in ENDPOINTS} for key, source in pairs.items()}


def risks(delta):
    if set(delta) != set(GROUPS):
        raise ValueError("All eight comparison groups are required")
    harms = [(-r[p+"In"], 3*r[p+"Low"], 10*r[p+"VeryLow"])
             for r in delta.values() for p in ("sensor", "plasma")]
    p = max(Fraction(), max(max(components) for components in harms))
    rescue = max(Fraction(), max(r["rescues"] for r in delta.values()))
    interventions = [r["edits"] for group, r in delta.items() if group[-1] == "standard"]
    return (p, rescue, max(Fraction(), max(interventions)), sum(interventions)/4,
            sum(sum(triple) for triple in harms)/len(harms))


def ranking(rows, group="search"):
    delta = contrasts(rows, group)
    scores = []
    summary = []
    for arm, index in ARMS[1:]:
        data = {g: delta[arm, index, g] for g in GROUPS}
        key = (*risks(data), index)
        scores.append(key)
        for (family, meal, policy), values in data.items():
            summary.append(dict(index=index, model=family, meal=meal, policy=policy,
                                **{k: float(v) for k, v in values.items()}))
    order = []
    for rank, key in enumerate(sorted(scores), 1):
        index = key[-1]
        stats = {"PRAMS"[i]: float(value) for i, value in enumerate(key[:-1])}
        exact = {"PRAMS"[i]+"_exact": str(value) for i, value in enumerate(key[:-1])}
        order.append(dict(rank=rank, index=index, **parameters(index), **stats, **exact))
    return order, summary
