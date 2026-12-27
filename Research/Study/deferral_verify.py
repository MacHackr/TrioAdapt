"""Independent TA-14 cross-check via augmented least squares and integer aggregations on a common time grid."""
from __future__ import annotations

import argparse
import csv
from fractions import Fraction
import json
from math import ceil, lcm
from pathlib import Path

import numpy as np

from deferral import FEATURES, MODELS, TOTAL, ZONE
from deferral_fit import SELECTION, locked
from deferral_runner import FOLDER
from fork_runner import publish
from prefix_controls import signature
from prefix_series import encode

TOLERANCE = 1e-10
RANKS = (10, 20, 35, 50, 75, 100)
GRID = lcm(TOTAL, 6*240)


def observations(group):
    if group not in ("fit", "select"):
        raise ValueError("This audit must not read any other experiment")
    result = []
    with (FOLDER/(group+".csv")).open(newline="") as src:
        reader = csv.DictReader(src)
        for day in reader:
            alt = next(reader)
            if day["policy"] != "daily" or alt["policy"] != "first":
                raise ValueError("Unpaired source")
            available = day["opportunity"] != "0"
            when = int(day["opportunity"])-1
            due = available and day["actual"][when] == "+"
            x = [int(day[k]) if available else 0 for k in FEATURES]
            def edits(r):
                return sum(r["actual"].count(k) for k in "+d")
            delta = edits(alt) - edits(day)
            def change(k):
                return int(alt[k])-int(day[k])
            y = None
            if available:
                terms = [change(h+k) for h in ("", "next_") for k in (*ZONE, "rescues")]
                y = -100 if max(delta, *terms) > 0 else (100 if delta < 0 else 0)
            n = int(day["observed"])
            if GRID % n or n != int(alt["observed"]):
                raise ValueError("Unexpected observations")
            zones = [change(k)*(GRID//(TOTAL if k.startswith("plasma_") else n)) for k in ZONE]
            result.append(dict(group=(day["model"], day["controller"]), available=available, due=due,
                               x=x, y=y, measures=[*zones, change("rescues"), delta, int(y == -100)],
                               day=day["sha256"], alt=alt["sha256"]))
    return result


def coefficients(records, weights):
    x = np.asarray([r["x"] for r in records if r["available"]], dtype=np.float64)
    y = np.asarray([r["y"] for r in records if r["available"]], dtype=np.float64)
    k = len(FEATURES)
    if x.shape != (len(y), k) or len(weights) != k:
        raise ValueError("Unexpected dimensions")
    # Independent rectangular least squares. The intercept never enters the penalty.
    a = np.vstack((x, np.eye(k)[1:] * 200))
    b = np.concatenate((y, np.zeros(k-1)))
    solution, _, rank, _ = np.linalg.lstsq(a, b, rcond=None)
    error = float(np.max(np.abs(solution-np.array([float(w) for w in weights]))))
    if rank != k or not np.isfinite(error) or error > TOLERANCE:
        raise ValueError("Different numerical solution")
    return error


def apply(records, weights):
    x = np.asarray([r["x"] for r in records], dtype=np.int64)
    scores = x @ np.asarray(weights, dtype=np.int64)
    for r, score in zip(records, scores, strict=True):
        r["score"] = int(score) if r["available"] else None


def labels(group, records):
    with (SELECTION/(group+"-labels.csv")).open(newline="") as src:
        for record, earlier in zip(records, csv.DictReader(src), strict=True):
            def optional(name):
                return int(earlier[name]) if earlier[name] else None
            if (optional("score") != record["score"] or optional("label") != record["y"]
                    or int(earlier["impending"]) != int(record["due"])
                    or earlier["daily_sha256"] != record["day"] or earlier["first_sha256"] != record["alt"]):
                raise ValueError("Previous labels or decisions differ")


def alternate(records, p, boundary):
    domains = sorted({r["group"] for r in records})
    if len(domains) != 6:
        raise ValueError("Expected six domains")
    support = {k: 0 for k in MODELS}
    objectives = []
    for group in domains:
        block = [r for r in records if r["group"] == group]
        n = len(block)
        take = np.array([r["available"] and (p == "always" or (p != "never" and r["score"] >= boundary))
                         for r in block], dtype=np.int64)
        support[group[0]] += int(take @ np.array([r["due"] for r in block], dtype=np.int64))
        combined = take @ np.array([r["measures"] for r in block], dtype=np.int64)
        zone = max(0, *(int(v)*k for k, v in zip((1, 3, 10)*2, combined[:6], strict=True)))
        objectives.append([Fraction(100*zone, GRID*n), *(Fraction(int(v), n) for v in combined[6:])])
    columns = list(zip(*objectives, strict=True))
    values = [max(0, *c) for c in columns[:3]] + [sum(c)/6 for c in columns[2:]]
    keys = ("worst_weighted_pp", "worst_rescues", "worst_edits", "mean_edits", "loss_fraction")
    return dict(p=p, threshold=boundary, sufficient=all(support[k] >= 4 for k in MODELS),
                **support, **dict(zip(keys, map(str, values), strict=True))), values


def compare(records, boundaries):
    if len(boundaries) != len(RANKS):
        raise ValueError("Expected six boundaries")
    results = [alternate(records, p, b) for p, b in zip(RANKS, boundaries, strict=True)]
    supported = [(obj, i) for i, (row, obj) in enumerate(results) if row["sufficient"]]
    chosen = min(supported)[1] if supported else 5
    results += [alternate(records, k, None) for k in ("never", "always")]
    return [result for result, _ in results], results[chosen][0]


def verify():
    model = locked()
    choice = json.loads((SELECTION/"choice.json").read_bytes())
    train, calibration = observations("fit"), observations("select")
    weights = tuple(map(Fraction, choice["exact"]))
    error = coefficients(train, weights)
    fixed = [round(w*10**6) for w in weights]
    if tuple(fixed) != model.weights:
        raise ValueError("Unexpected rounding")
    for group, records in (("fit", train), ("select", calibration)):
        apply(records, fixed)
        labels(group, records)
    s = np.array([r["score"] for r in train if r["available"]], dtype=np.int64)
    boundaries = [-int(np.partition(-s, i)[i]) for i in (ceil(len(s)*p/100)-1 for p in RANKS)]
    options, best = compare(calibration, boundaries)
    if options != choice["candidates"] or best != choice["chosen"] or best["threshold"] != model.threshold:
        raise ValueError("Support, objectives or selected threshold differ")
    record = dict(choice_sha256=signature(SELECTION/"choice.json"), verifier_sha256=signature(Path(__file__)),
                  training=len(train), calibration=len(calibration), training_opportunities=len(s),
                  tolerance=TOLERANCE, within_tolerance=True, integer_grid=GRID,
                  candidates=len(options), selected_position=best["p"], selected_threshold=model.threshold)
    return error, encode(record)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    error, record = verify()
    if args.write:
        publish(SELECTION, "verification.json", record)
    if (SELECTION/"verification.json").read_bytes() != record:
        raise ValueError("Changed independent verification")
    print("All 8 decisions and 5 exact objectives agree. Maximum coefficient error:", error)
