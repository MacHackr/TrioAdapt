"""Independent TA-16 check via extremal constant trajectories and the historical TA-01 timekeeper."""
from __future__ import annotations

import argparse
import csv
from dataclasses import replace
from functools import lru_cache

from factor_analysis import DEST, STUDIES, inputs, methods, report
from inference import event_horizon, key
from metrics import DAY, HOUR, timing
from paired_evidence import evidence


def read(path):
    with path.open(newline="") as src:
        reader = csv.DictReader(src)
        if not reader.fieldnames or len(reader.fieldnames) != len(set(reader.fieldnames)):
            raise ValueError(f"{path}: nonunique header")
        return list(reader)


def require(value):
    if not value:
        raise ValueError("Inconsistent factor-bound evidence")


@lru_cache(maxsize=16384)
def witness(trio, prior, scenario):
    """If even the best constant trajectory cannot trigger the old clock, no in-range series can."""
    up = scenario.endswith("Up") or scenario in ("up", "reverse")
    if up:
        extreme = 1.2 if trio else 1.45
    else:
        extreme = .7 if trio else .65
    result = timing(scenario, [extreme] * (6 * DAY), prior)
    require(result["response_h"] in (None, 6))
    return extreme, result["response_h"] == 6


def verify_signals(plan, stage, source, folder):
    label = plan + "-" + stage
    signals = read(folder / (label + "-signals.csv"))
    values = {}
    needed = {c for c in source if (c.arm == "trio") == (stage == "trio") and event_horizon(c.scenario)}
    for row in signals:
        c = key(row)
        require(c in needed and c not in values)
        before = source[c]
        prior = before["pre_factor"]
        extreme, possible = witness(c.arm == "trio", prior, c.scenario)
        require(row["stimuli"] == before["stimuli"] and float(row["prior"]) == prior)
        require(float(row["limit"]) == extreme and float(row["extreme_ratio"]) == extreme / prior)
        require(row["side"] == ("high" if extreme > 1 else "low"))
        magnitude = 6 if c.scenario.startswith("mild") else 20 if c.scenario.startswith("strong") else 12.5
        target = (100 + (magnitude if extreme > 1 else -magnitude)) / 100
        require(float(row["target_ratio"]) == target)
        require(row["accessible"] == str(int(possible)) and int(row["event_hours"]) == event_horizon(c.scenario))
        tick = int(row["response_tick"]) if row["response_tick"] else None
        require(before["response_h"] == (None if tick is None else tick / HOUR))
        require(possible or tick is None)
        require(int(row["by24"]) == before["hit24"] and int(row["by_end"]) == before["hit144"])
        values[c] = row
    require(needed == set(values))
    if plan != "stress":
        # TA-13 verifies the common run-in bytes and invariant meal/noise tape across the ten worlds.
        worlds, _ = evidence(plan, stage)
        for c, row in values.items():
            origin = replace(c, scenario="stable", policy="fixed")
            group = worlds[origin]
            if c.policy == "fixed":
                clocks = {item["scenario"]: item["prior_response"] for item in group["factors"]}
                require((int(row["response_tick"]) if row["response_tick"] else None) == clocks[c.scenario])
    return values


def population(labels, rows):
    return {c for c in rows if c.arm == labels["arm"] and c.scenario == labels["scenario"] and
            c.policy == labels["policy"] and
            (labels["group"] != "offset-low" or c.seed == 9301) and
            (labels["group"] != "offset-high" or c.seed == 9302)}


def verify_counts(table, rows, others=None):
    seen = set()
    for entry in table:
        scope = tuple(entry[field] for field in ("group", "arm", "scenario", "policy", "period"))
        period = entry["period"]
        require(scope not in seen and period in ("by24", "by_end"))
        seen.add(scope)
        subset = population(entry, rows)
        require(int(entry["n"]) == len(subset) > 0)
        require(int(entry["profiles"]) == len({c.subject for c in subset}))
        horizon = event_horizon(entry["scenario"])
        require(int(entry["hours"]) == (min(horizon, 24) if period == "by24" else horizon))
        open_a = {c for c in subset if rows[c]["accessible"] == "1"}
        hits = {c for c in subset if rows[c][period] == "1"}
        require(hits <= open_a)
        if others is None:
            late = {c for c in subset if rows[c]["by_end"] == "1"} - hits
            counts = dict(accessible=len(open_a), excluded=len(subset-open_a), hits=len(hits),
                          later=len(late), open_without_hit=len(open_a-hits-late))
        else:
            matches = {c: others[replace(c, arm="trio")] for c in subset}
            open_b = {c for c in subset if matches[c]["accessible"] == "1"}
            baseline = {c for c in subset if matches[c][period] == "1"}
            require(baseline <= open_b)
            overlap = open_a & open_b
            delta = len(hits - baseline) - len(baseline - hits)
            left, right = len(hits & overlap), len(baseline & overlap)
            outside = len(hits - overlap) - len(baseline - overlap)
            counts = dict(both=len(overlap), method_only=len(open_a-open_b), trio_only=len(open_b-open_a),
                          neither=len(subset-open_a-open_b), hits_method=len(hits), hits_trio=len(baseline),
                          common_hits_method=left, common_hits_trio=right, difference=delta,
                          common_part=left-right, other_part=outside)
            for name in ("difference", "common_part", "other_part"):
                require(float(entry[name+"_pp"]) == 100 * counts[name] / len(subset))
            for name, count in (("conditional_method_pct", left), ("conditional_trio_pct", right)):
                require(float(entry[name]) == 100 * count / len(overlap) if overlap else entry[name] == "")
        require(all(int(entry[k]) == v for k, v in counts.items()))
    return seen


def check(plan, trio=False):
    report(plan, trio, False)
    source = inputs(plan, trio)
    records = verify_signals(plan, "controllers", source, DEST)
    require(set(c.arm for c in records) == set(methods(plan)))
    panels = verify_counts(read(DEST / (plan+"-controllers-groups.csv")), records)
    if trio:
        other = verify_signals(plan, "trio", source, DEST)
        verify_counts(read(DEST / (plan+"-trio-groups.csv")), other)
        require(panels == verify_counts(read(DEST / (plan+"-trio-contrasts.csv")), records, other))
    print(f"{plan}: {len(records)} individual witnesses and {len(panels)} panels verified.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plans", nargs="+", choices=STUDIES)
    parser.add_argument("--trio", action="store_true")
    args = parser.parse_args()
    for plan in args.plans:
        check(plan, args.trio)


if __name__ == "__main__":
    main()
