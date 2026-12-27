"""TA-26 post hoc. A short additive certificate independent of the split enumeration."""
from __future__ import annotations

import argparse
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from app_plasma import materialize
from exposure import table

ROOT = Path(__file__).resolve().parents[1]/"Results"
COHORTS = {
    "primary": ("TA01",tuple(range(3,11)), (4101,4102,4103,4104)),
    "transfer": ("TA03",tuple(range(101,109)),(8101,8102)),
}
DIRECTIONS = ("up","down")
POLICIES = ("fixed","standard")
METRICS = ("tir","tbr70","tbr54")
KEYS = (*product(DIRECTIONS,POLICIES,METRICS), ("up","standard","edits"),("down","standard","edits"))


def exact(value, metric):
    raw = Decimal(value)
    if not raw.is_finite() or raw < 0:
        raise ValueError("Invalid value")
    if metric == "edits":
        if raw > 3 or int(raw) != raw:
            raise ValueError("Impossible number of edits")
        return int(raw)
    count = raw * 1728 / 100
    if raw > 100 or abs(count-round(count)) > Decimal("1e-10"):
        raise ValueError("Not a six-day five-minute count")
    return round(count)


def load(plan, root):
    label,ids,seeds = COHORTS[plan]
    archive = json.loads((root/"TA26"/(plan+".json")).read_bytes())
    pieces = {
        "trio": f"{label}/{plan}-trio.csv",
        "adapt": f"{label}/{plan}-adapt-ablation.csv",
        "combined": f"TA04/{plan}-reversible-calibrated-combined.csv",
        "memory": f"TA07/{plan}-combined-constant-current-memory.csv",
        "regime": f"TA10/Reference/{plan}.csv",
        "regimeMemory": f"TA10/Reference/{plan}.csv",
        "pool": f"TA21/{plan}-measurements.csv",
        "onlineBand": f"TA22/{plan}-measurements.csv",
    }
    if archive["arms"] != list(pieces) or archive["profiles"] != list(ids) or archive["starts"] != list(seeds):
        raise ValueError("Different cohort or procedure list")
    observed,tapes = {},{}
    for arm,path in pieces.items():
        file = root/path
        if file.is_symlink() or sha256(file.read_bytes()).hexdigest() != archive["inputs"][path]:
            raise ValueError("Input differs from the original census")
        missing = set(product(ids,seeds,DIRECTIONS,POLICIES))
        with file.open(newline="",encoding="utf-8") as src:
            for row in csv.DictReader(src):
                if row["arm"] != arm or row["scenario"] not in DIRECTIONS:
                    continue
                identity = (int(row["subject"]), int(row["seed"]), row["scenario"], row["policy"])
                if (identity not in missing or row["option"] != "nominal" or Decimal(row["coverage"]) != 100
                        or tapes.setdefault(identity,row["stimuli"]) != row["stimuli"]):
                    raise ValueError("Nonunique or mismatched trial")
                missing.remove(identity)
                for key in (*METRICS,"edits"):
                    observed[arm,*identity,key] = exact(row[key], key)
        if missing:
            raise ValueError("Missing complete profiles")
    return observed,ids,seeds,list(pieces)[1:]


def bound(data,ids,seeds,arms,key):
    # For each profile choose the optimum for this ONE endpoint only.
    # No inter-profile constraint can exceed this sum, even by randomization.
    scenario,policy,metric = key
    best = max if metric == "tir" else min
    columns = {}
    for subject in ids:
        def score(arm):
            return sum(data[arm,subject,seed,scenario,policy,metric] for seed in seeds)
        columns[f"{subject:03}"] = best(map(score,arms))-score("trio")
    total = sum(columns.values())
    feasible = total < 0 if metric == "edits" else total >= 0 if metric == "tir" else total <= 0
    return dict(scenario=scenario,policy=policy,metric=metric,unit="edits" if metric == "edits" else "ticks",
                **columns,total=total,feasible=feasible)


def run(plan, write=False, root=ROOT):
    source = load(plan,root)
    results = [bound(*source,key) for key in KEYS]
    with (root/"TA26"/(plan+"-counts.csv")).open(newline="", encoding="utf-8") as src:
        [row] = [item for item in csv.DictReader(src) if item["k"] == "8"]
    blocked_times = sum(not r["feasible"] for r in results[:12])
    blocked_changes = sum(not r["feasible"] for r in results[12:])
    if ((blocked_times and int(row["sensor"])) or (blocked_changes and int(row["fewer"])) or
            (row["best_times_if_fewer"] and int(row["best_times_if_fewer"]) > 12 - blocked_times)):
        raise ValueError("Enumeration contradicts the additive bound")
    materialize(table(results),root/"TA26"/(plan+"-limits.csv"),write)
    print(plan, "14 separate bounds verified. Impossible endpoints:", blocked_times, blocked_changes)


if __name__ == "__main__":
    opts = argparse.ArgumentParser(description=__doc__)
    opts.add_argument("plan", choices=(*COHORTS,"all"))
    opts.add_argument("--write",action="store_true")
    args = opts.parse_args()
    for name in COHORTS if args.plan == "all" else (args.plan,):
        run(name,args.write)
