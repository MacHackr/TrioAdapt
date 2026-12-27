"""Verify the exact TA-25c grid independently of the page layout."""
from __future__ import annotations

import argparse
from itertools import product
import json

from files import RESULTS, SCENARIOS, deliver, read, require, rows, sha

STANDARD = (12, 3, 73, 2)
MAIN = "_".join(map(str, STANDARD))
KEYS = tuple("_".join(str(v + d) for v, d in zip(STANDARD, direction, strict=True))
             for direction in product((-1, 0, 1), repeat=4))
PAIRS = {"sustained": ("up", "down"), "temporary": ("pulseUp", "pulseDown")}
SIGNALS = ("target_min", "low70_min", "low54_min")
COLUMNS = (*SIGNALS, *("plasma_"+s for s in SIGNALS), "rescues", "edits")


def parse_groups(table):
    by_key = {}
    for row in table:
        key = row["rule"], row["scenario"]
        require(key not in by_key and int(row["n"]) == 32, "Repeated group or changed denominator")
        item = {}
        for metric in COLUMNS:
            a, b, d = (int(row[k+"_"+metric]) for k in ("adapt", "trio", "delta"))
            require(a-b == d and min(a, b) >= 0, "Incorrect difference")
            if metric.endswith("_min"):
                require(max(a,b) <= 6*1440*32 and not (a%5 or b%5), "Invalid total duration")
            item[metric] = [a,b]
        for prefix in ("", "plasma_"):
            for arm in (0,1):
                target, low, very = (item[prefix+s][arm] for s in SIGNALS)
                require(very <= low and target+low <= 6*1440*32, "Inconsistent ranges")
        by_key[key] = item
    require(set(by_key) == set(product(("fixed", *KEYS), SCENARIOS)), "Incomplete group grid")
    return by_key


def delta(pair):
    return pair[0]-pair[1]


def criteria(key, groups):
    conditions = {}
    for scenario in PAIRS["sustained"]:
        record = groups[key, scenario]
        for metric in SIGNALS:
            change = delta(record[metric])
            conditions[scenario+"_"+metric] = int(change >= 0 if metric == "target_min" else change <= 0)
        if key != "fixed":
            conditions[scenario+"_edits"] = int(delta(record["edits"]) < 0)
    return conditions


def verify_comparison(item, values):
    pair = PAIRS[item["window"]]
    up, down, stable = [delta(values[s]["edits"]) for s in (*pair, "stable")]
    direct = max(up, down)
    extra = max(up-stable, down-stable)
    best = max(direct, extra)
    tests = dict(up=up, down=down, stable=stable, up_extra=up-stable, down_extra=down-stable,
                 direct=direct, extra=extra, joint=best, direct_pass=int(direct<0), extra_pass=int(extra<0),
                 joint_pass=int(best<0))
    require(all(int(item[k]) == v for k,v in tests.items()), "Incorrect comparison")
    require(item["prior"] in ("undetermined", "guaranteed" if best < 0 else "excluded"), "Old bound violated")
    return [int(direct < 0), int(extra < 0), int(best < 0), int(item["prior"] == "undetermined")]


def compute(table, contrasts, checks):
    groups = parse_groups(table)
    by_key = {(row["rule"],row["window"]): row for row in contrasts}
    gates = {row["rule"]: row for row in checks}
    require(len(by_key) == len(contrasts) and set(by_key) == set(product(KEYS, PAIRS)), "Incomplete comparisons")
    require(len(gates) == len(checks) and set(gates) == set(KEYS), "Incomplete criteria")
    fixed = criteria("fixed",groups)
    result = {}
    for key in KEYS:
        values = {s: groups[key,s] for s in SCENARIOS}
        daily = criteria(key,groups)
        for label, criteria_set in (("fixed",fixed), ("daily",daily)):
            require(sum(criteria_set.values()) == int(gates[key][label]) and
                    all(int(gates[key][label+"_"+k]) == v for k,v in criteria_set.items()),
                    "Incorrect criterion")
        total = sum(daily.values()) + sum(fixed.values())
        require(total == int(gates[key]["total"]), "Incorrect score")
        windows = {name: verify_comparison(by_key[key,name], values) for name in PAIRS}
        result[key] = dict(values=values, windows=windows, total=total)
    require(sum(o["windows"]["sustained"][3] for o in result.values()) == 18, "Changed previous bounds")
    require(result[MAIN]["total"] == 12 and len(result) == 81, "Incorrect controls")
    return result


def group(root=RESULTS / "TA25c"):
    meta = json.loads(read(root / "report.json"))
    require(meta["original_histories"] == 640 and meta["daily_worlds"] == 25920 and meta["independent_checks"] == 2,
            "Incomplete completion")
    names = ("groups.csv", "comparisons.csv", "criteria.csv")
    require(all(sha(read(root/name)) == meta["outputs"][name] for name in names), "Changed study output")
    return compute(*(rows(root/name) for name in names))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    deliver("grid.js", "TrioRules", group(), write=args.write)
