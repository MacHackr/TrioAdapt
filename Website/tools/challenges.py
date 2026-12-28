"""Build the stress and sensitivity explorer from the original pairs, verifying their summaries."""
from __future__ import annotations

import argparse
from itertools import product
import json
from math import fsum, isclose

from files import RESULTS, deliver, number, read, require, rows

# Do not display incomplete cohorts, including those with a partially available original arm.
AVAILABLE = ("settings","model","stress")
STRESS = ("rampUp", "rampDown", "briefUp", "briefDown", "reverse", "gap", "bias", "compression",
          "peripheral", "hepatic", "slowAbsorption", "unannounced", "mildUp", "mildDown", "strongUp", "strongDown")
PLANS = {
    "settings": (6101, ("up", "down"), ("strict", "lenient"), ("nominal",)),
    "model": (7101, ("up", "down", "stable"), ("fixed",), ("quest", "noRescue")),
    "stress": (5101, STRESS, ("fixed",), ("nominal",)),
}
MEASURES = ("tir", "tbr70", "tbr54", "plasma_tir", "plasma_tbr70", "plasma_tbr54", "edits", "rescues")
BOOTSTRAP = dict(method="paired percentile linear", n=10000, seed=20261226, unit="subject")


def condition(row):
    return row["scenario"], row["policy"], row["option"]


def evaluate(left, right, stat, metric):
    require(len(left) == len(right) == 16, "Unpaired entries")
    raw = [number(stat[k]) for k in ("left", "right", "difference", "lo", "hi")]
    a, b, delta, low, high = raw
    require(all(isclose(x, y, rel_tol=1e-10, abs_tol=1e-10) for x, y in (
        (a, fsum(left)/16), (b, fsum(right)/16), (delta, a-b))) and low <= high, "Summary mismatch")
    lower = sum(i < j for i, j in zip(left, right))
    higher = sum(i > j for i, j in zip(left, right))
    require([lower, 16-lower-higher, higher] == [int(stat[k]) for k in ("lower", "equal", "higher")],
            "Unmatched paired directions")
    if metric in ("edits", "rescues"):
        require(all(isinstance(x, int) and x >= 0 for x in left + right), "Noninteger event count")
        return {"left": sum(left), "right": sum(right), "lower": lower, "higher": higher}
    require(all(0 <= v <= 100 for v in left + right), "Invalid percentage")
    return {"left": a, "right": b, "lo": low, "hi": high, "lower": lower, "higher": higher}


def collect(plan, parts, table):
    seed, events, policies, options = PLANS[plan]
    pairs = tuple(product(range(3, 11), (seed, seed + 1)))
    cells = tuple(product(events, policies, options))
    index = {}
    for arm, records in parts.items():
        for row in records:
            key = (arm, condition(row), (int(row["subject"]), int(row["seed"])))
            require(row["arm"] == arm and key not in index and key[1] in cells and key[2] in pairs,
                    "Duplicate or unknown case")
            expected = 100 * 5 / 6 if row["scenario"] == "gap" else 100
            require(isclose(number(row["coverage"]), expected) and number(row["plasma_coverage"]) == 100,
                    "Wrong availability")
            index[key] = row
    expected = set(product(("adapt", "trio"), cells, pairs))
    require(set(index) == expected, "Missing case")
    stats = {}
    for row in table:
        metric = row["metric"]
        key = condition(row), metric
        if metric in MEASURES:
            require(key not in stats and key[0] in cells and row["plan"] == plan and
                    (row["left_arm"], row["right_arm"]) == ("adapt", "trio") and
                    (row["n_pairs"], row["n_subjects"]) == ("16", "8"), "Unexpected comparison")
            stats[key] = row
    require(len(stats) == len(cells)*len(MEASURES), "Incomplete summary")
    out = []
    for cell in cells:
        data = [[index[arm, cell, pair] for pair in pairs] for arm in ("adapt", "trio")]
        require(all(a["stimuli"] == b["stimuli"] and len(a["stimuli"]) == 64 for a,b in zip(*data)),
                "Unmatched stimuli")
        values = {}
        for metric in MEASURES:
            values[metric] = evaluate(*[[number(row[metric]) for row in arm] for arm in data],
                                      stats[cell, metric], metric)
        require(cell[1] != "fixed" or not (values["edits"]["left"] or values["edits"]["right"]),
                "Changed fixed profile")
        require(cell[2] != "noRescue" or not (values["rescues"]["left"] or values["rescues"]["right"]),
                "Intervention disabled")
        out.append(dict(scenario=cell[0], policy=cell[1], option=cell[2], values=values))
    return out


def load(plan, root=RESULTS):
    folder = root / "TA01"
    parts = {"adapt": [r for r in rows(folder/f"{plan}-adapt-ablation.csv") if r["arm"] == "adapt"],
             "trio": rows(folder/f"{plan}-trio.csv")}
    path = root / "Analysis" / (plan+"-vs-trio")
    meta = json.loads(read(path.with_suffix(".json")))
    require(meta["bootstrap"] == BOOTSTRAP and meta["gate"] is None and meta["plan"] == plan and
            meta["left"] == "adapt" and meta["right"] == "trio", "Incorrect protocol")
    return parts, rows(path.with_suffix(".csv"))


def group(plan):
    return collect(plan, *load(plan))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    deliver("challenges.js", "TrioChallenges", {name: group(name) for name in AVAILABLE}, write=args.write)
