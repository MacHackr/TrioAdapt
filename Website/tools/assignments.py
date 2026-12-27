"""Verify the complete profile counts and project the independent bounds for the website."""
from __future__ import annotations

import argparse
import json
from itertools import product
from math import comb

from files import RESULTS, deliver, require, read, rows, sha

AVAILABLE = ("primary","transfer")
COHORTS = {
    "primary": (tuple(range(3, 11)), (4101, 4102, 4103, 4104)),
    "transfer": (tuple(range(101, 109)), (8101, 8102)),
}
ARMS = ["trio", "adapt", "combined", "memory", "regime", "regimeMemory", "pool", "onlineBand"]
RULES = ("profile", "profile_or_trio", "uniform", "uniform_or_trio")
METRICS = ("tir", "tbr70", "tbr54")
TIMES = tuple(product(("up", "down"), ("fixed", "standard"), METRICS))
EDITS = (("up", "standard", "edits"), ("down", "standard", "edits"))
EXTRA = ("main_each_profile", "main_model", "main_stable", "main_return")
COLUMNS = ("draws", "sensor", "fewer", "main", *EXTRA, "main_all")


def counts(table):
    require(len(table) == 9, "Missing replacement counts")
    result = []
    for k, row in enumerate(table):
        item = {key: int(row[key]) for key in COLUMNS}
        n = item["draws"]
        require(int(row["k"]) == k and n == comb(8, k) * 7**k, "Incomplete set of assignments")
        require(all(0 <= j <= n for j in item.values()), "Invalid counts")
        low = max(0, item["sensor"] + item["fewer"] - n)
        require(low <= item["main"] <= min(item["sensor"], item["fewer"]), "Invalid intersection")
        require(all(item["main_all"] <= item[col] <= item["main"] for col in EXTRA), "Invalid subsets")
        require(k or (item["sensor"] == 1 and item["fewer"] == 0), "All-original tie")
        if item["main"]:
            require(int(row["best_times_if_fewer"]) == 12, "Invalid successful assignment")
        elif item["fewer"]:
            require(0 <= int(row["best_times_if_fewer"]) < 12, "Invalid failed assignment")
        result.append(item)
    return result


def feasible(metric, total):
    if metric == "edits":
        return total < 0
    return total >= 0 if metric == "tir" else total <= 0


def bounds(table, profiles):
    result = {}
    seen = set()
    for row in table:
        key = (row["scenario"], row["policy"], row["metric"])
        require(key in TIMES + EDITS and key not in seen, "Unknown or duplicate bound")
        seen.add(key)
        require(row["unit"] == ("ticks" if key in TIMES else "edits"), "Mismatched bound unit")
        values = [int(row[f"{i:03}"]) for i in profiles]
        total = int(row["total"])
        require(sum(values) == total and str(feasible(key[2], total)) == row["feasible"], "Invalid bound")
        scenario, policy, metric = key
        result[f"{scenario}-{metric}-{policy}"] = [v * (1 if metric == "edits" else 5) for v in values]
    require(len(seen) == 14, "Missing bound")
    return result


def held(table, starts):
    require(len(table) == len(RULES) * (1 + len(starts)), "Missing held-out tests")
    out = {}
    for mode in RULES:
        group = {r["held"]: r for r in table if r["rule"] == mode}
        require(set(group) == {"all", *map(str, starts)}, "Missing start")
        together = group.pop("all")
        require(int(together["pairs"]) == 8 * len(starts) and
                all(int(r["pairs"]) == 8 for r in group.values()), "Mismatched denominators")
        scores = []
        for endpoint in TIMES + EDITS:
            name = "_".join(endpoint)
            value = int(together[name])
            require(value == sum(int(r[name]) for r in group.values()), "Mismatched held-out sum")
            scores.append(feasible(endpoint[2], value))
        require(sum(scores[:12]) == int(together["passed_times"]) and
                sum(scores[12:]) == int(together["passed_edits"]) and
                str(all(scores)) == together["main"], "Wrong held-out classification")
        out[mode] = [sum(scores[:12]), *[int(together["_".join(k)]) for k in EDITS]]
    return out


def group(plan, root=RESULTS / "TA26"):
    profiles, starts = COHORTS[plan]
    meta = json.loads(read(root / (plan + ".json")))
    require(meta["plan"] == plan and meta["arms"] == ARMS and meta["assignments"] == 8**8 and
            meta["profiles"] == list(profiles) and meta["starts"] == list(starts), "Wrong group")
    for suffix in ("counts", "held", "folds", "variation"):
        name = f"{plan}-{suffix}.csv"
        require(meta["outputs"][name] == sha(read(root / name)), "Changed assignment report")
    return {"counts": counts(rows(root / (plan + "-counts.csv"))),
            "bounds": bounds(rows(root / (plan + "-limits.csv")), profiles),
            "held": held(rows(root / (plan + "-folds.csv")), starts),
            "profiles": [f"{i:03}" for i in profiles], "starts": len(starts)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    deliver("assignments.js", "profileAssignments", {name: group(name) for name in AVAILABLE}, write=args.write)
