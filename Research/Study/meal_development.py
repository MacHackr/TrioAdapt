"""Explore the already selected TA-07 candidate. This report has no role in selecting an index."""
from __future__ import annotations

import argparse
from fractions import Fraction
from itertools import product
from pathlib import Path
from statistics import fmean

from campaign import write_summary
from forecast_search import FAMILIES, N
from meal_freeze import BINARY
from meal_results import reproduce
from meal_runner import OUTPUT, digest
from meal_search import BASE, CONSTANT, MATRIX, SCENARIOS

METRICS = ("tir", "low", "veryLow", "modelLow", "modelVeryLow", "rescues", "edits", "d2_tir")


def measure(row, name):
    if name == "tir":
        return Fraction(100*(row["observed"]-row["outside"]), row["observed"])
    if name == "d2_tir":
        return Fraction(100*(row["dayTwo"]-row["dayTwoOutside"]), row["dayTwo"])
    if name in ("rescues", "edits"):
        return Fraction(row[name])
    return Fraction(100*row[name], N if name.startswith("model") else row["observed"])


def label(key):
    return "-".join(map(str, key))


def paired(data, candidate, other, family, profiles, scene, policy):
    cells = [k for k in MATRIX if k[0] in profiles and (scene == "all" or k[2] == scene)
             and (policy == "all" or k[3] == policy)]
    x = [data[candidate][k] for k in cells]
    y = [data[other][k] for k in cells]
    levels = [sum(r["assessed"][i] for r in x) for i in range(4)]
    row = dict(family=family, scenario=scene, policy=policy, arm=candidate[0], index=candidate[1],
               control=other[0], control_index=other[1], n=len(cells), announcements=sum(levels),
               changed=sum(levels[1:]), trajectories_changed=sum(sum(r["assessed"][1:]) > 0 for r in x))
    for metric in METRICS:
        left = [measure(r["summary"], metric) for r in x]
        right = [measure(r["summary"], metric) for r in y]
        diff = [a-b for a, b in zip(left, right, strict=True)]
        adverse = min if metric.endswith("tir") else max
        worst = adverse(diff)
        row.update({metric+"_delta": fmean(diff), metric+"_left": fmean(left), metric+"_right": fmean(right),
                    metric+"_decrease": sum(v < 0 for v in diff), metric+"_increase": sum(v > 0 for v in diff),
                    metric+"_worst": float(worst), metric+"_case": label(cells[diff.index(worst)])})
    return row


def compile_report(data, selected):
    candidate = ("memory", selected)
    controls = (BASE, CONSTANT, ("current", selected))
    for (family, profiles), other in product(FAMILIES, controls):
        for scene in ("all", *SCENARIOS):
            for policy in ("all", "fixed", "standard"):
                yield paired(data, candidate, other, family, profiles, scene, policy)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=OUTPUT)
    parser.add_argument("--binary", type=Path)
    args = parser.parse_args()
    if args.binary and args.root.resolve() == OUTPUT.resolve():
        parser.error("Use a separate folder for a different build")
    data, preferred = reproduce(digest(args.binary.read_bytes()) if args.binary else BINARY, args.root)
    rows = list(compile_report(data, preferred["index"]))
    write_summary(args.root/"development.csv", rows)
    for r in rows:
        if r["scenario"] == "all" and r["policy"] == "all":
            print(r["family"], r["control"], r["n"], r["trajectories_changed"], "changed trajectories",
                  r["low_increase"], "with higher TBR70", r["low_worst"], r["low_case"])


if __name__ == "__main__":
    main()
