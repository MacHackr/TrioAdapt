"""Read the individual follow-up comparisons without mixing cohorts, arms or references."""
from __future__ import annotations

import argparse
from functools import lru_cache
import json

from files import RESULTS, deliver, read, require, rows, sha
from study import checked_comparison

MEASURES = ("tir","tbr70","tbr54","edits","rescues","plasma_tir","plasma_tbr70","plasma_tbr54")
N = {"primary": (8,32), "transfer": (8,16), "validation": (8,8), "coordination": (8,8), "offset": (4,8)}
COMMON = ["adapt","combined","memory","regime","regimeMemory"]
ARMS = {
    "primary": [*COMMON,"pool","onlineBand"],
    "transfer": [*COMMON,"pool","onlineBand"],
    "validation": COMMON,
    "coordination": COMMON[1:],
    "offset": COMMON,
    "dynamic": ["logarithmic","sigmoid"],
}
# Only publish entire cohorts with their own denominators and original reference.
AVAILABLE = ("primary","validation","coordination","offset","transfer","dynamic")
LOCATION = {"regime":"TA10/Comparisons", "regimeMemory":"TA10/Comparisons",
            "pool":"TA21/Analysis","onlineBand":"TA22/Analysis"}


def criterion(metric, values):
    x, lo, hi = [values[k] for k in ("difference","lo","hi")]
    require(lo <= hi, "Reversed interval")
    if metric == "tir":
        ok, yes, no = x >= 0, lo >= 0, hi < 0
    elif metric in ("tbr70","tbr54"):
        ok, yes, no = x <= 0, hi <= 0, lo > 0
    elif metric == "edits":
        ok, yes, no = x < 0, hi < 0, lo >= 0
    else:
        raise ValueError("Unexpected criterion")
    return ok, "meets" if yes else "contradicts" if no else "uncertain"


def verify_checks(values):
    counts = [0,0]
    for key, group in values.items():
        scenario, policy = key.split("-")
        for metric, value in group.items():
            applies = scenario in ("up","down") and (metric in ("tir","tbr70","tbr54")
                                                     or (metric == "edits" and policy == "standard"))
            require(("point" in value) == applies, "Criterion assigned to the wrong outcome")
            if applies:
                ok, certainty = criterion(metric,value)
                require(ok == value["point"] and certainty == value["interval"], "Wrong criterion classification")
                counts[0] += int(ok)
                counts[1] += int(certainty == "meets")
    return counts


@lru_cache(maxsize=1)
def offsets():
    folder = RESULTS/"TA11/Comparisons"
    return json.loads(read(folder/"trio-details.json")),rows(folder/"trio-effects.csv")


def alternative(name, column):
    plan, left, right = ("primary","adapt",column) if name == "dynamic" else (name,column,"trio")
    subjects, pairs = N[plan]
    if plan == "offset":
        meta, data = offsets()
        label = "TA11/Comparisons/trio-effects.csv"
        [report] = [row for row in meta if (row["plan"],row["left"],row["right"]) == (plan,left,right)]
        cells = [row for row in data if (row["plan"],row["left_arm"],row["right_arm"]) == (plan,left,right)]
    else:
        folder = LOCATION.get(left, "Analysis")
        middle = "" if left == "adapt" else "-"+left
        stem = f"{folder}/{plan}{middle}-vs-{right}"
        label = stem+".csv"
        report = json.loads(read(RESULTS/(stem+".json")))
        cells = rows(RESULTS/label)
    values = checked_comparison(report,cells,plan,left,right,subjects,pairs,MEASURES)
    counts = verify_checks(values)
    data = {}
    for key, group in values.items():
        data[key] = {}
        for metric, value in group.items():
            item = [value[k] for k in ("left","right","difference","lo","hi")]
            if metric in ("edits","rescues"):
                require(all(abs(n*pairs-round(n*pairs)) < 1e-8 for n in item[:3]), "Noninteger event totals")
            data[key][metric] = item
    return dict(plan=plan, left=left,right=right,source=label,sha256=sha(read(RESULTS/label)),
                pairs=pairs,subjects=subjects,passes=counts,data=data)


def build():
    return {name:[alternative(name,arm) for arm in ARMS[name]] for name in AVAILABLE}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    values = build()
    deliver("alternatives.js","TrioComparisons",values,write=args.write)
    for name, comparisons in values.items():
        print(name, [(item["left"],item["right"],item["passes"]) for item in comparisons])
