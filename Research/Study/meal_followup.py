"""Independent TA-07 cross-checks and day-specific signal changes, including carryover from the two run-in days."""
import argparse
from collections import defaultdict
import csv
from dataclasses import replace
from fractions import Fraction
from hashlib import sha256
import json
from statistics import fmean

from analyze import MEAL_ARMS, MEAL_PLANS, RESULTS, dataset
from campaign import cases, write_summary
from inference import HASH, MAIN_ZONES, exact, key


def verify_counts(row, case, result):
    if (row["sha256"] != result["sha256"] or row["stimuli"] != result["stimuli"]
            or not HASH.fullmatch(row["evidence_sha256"])):
        raise ValueError(f"{case.key}: unrelated signal record")
    count = 12 if case.scenario == "unannounced" else 18
    all_days = [int(row[f"total_{i}"]) for i in range(4)]
    measured = [int(row[f"assessed_{i}"]) for i in range(4)]
    changes = [int(row[f"changed_d{d}"]) for d in range(1, 7)]
    first = int(row["first_change_min"]) if row["first_change_min"] else None
    changed = int(row["changed"])
    pre = sum(all_days[1:]) - sum(measured[1:])
    if (int(row["opportunities"]) != count or sum(measured) != count or sum(all_days) != count + 6
            or sum(measured[1:]) != changed or sum(changes) != changed or pre < 0
            or any(not 0 <= m <= a for m, a in zip(measured, all_days, strict=True))
            or any(not 0 <= x <= count//6 for x in changes)
            or (case.arm == "combined" and all_days[0] != count+6)
            or (case.arm == "constant" and all_days[1] != count+6)
            or (first is not None) != bool(changed)):
        raise ValueError(f"{case.key}: inconsistent amount of interventions")
    if changed:
        onset = next(j for j, num in enumerate(changes) if num > 0)
        if first % 5 or first//1440 != onset:
            raise ValueError(f"{case.key}: inconsistent timing")
    return pre, changes


def read(plan, root=RESULTS):
    folder = root / "TA07"
    source = folder / f"{plan}-choices.csv"
    manifest = json.loads((folder / f"{plan}-manifest.json").read_bytes())
    summary = folder / f"{plan}-{'-'.join(MEAL_ARMS)}.csv"
    if (manifest["plan"] != plan or manifest["selected"] != 5
            or sha256(source.read_bytes()).hexdigest() != manifest["events_sha256"]
            or sha256(summary.read_bytes()).hexdigest() != manifest["sha256"]):
        raise ValueError("Unexpected TA-07 measurement export")
    values = dataset(plan, "combined", root, "memory")
    planned = cases(plan, MEAL_ARMS)
    if len(planned) != manifest["trials"]:
        raise ValueError("Missing signal measurements")
    decisions = {}
    with source.open(newline="") as stream:
        for case, row in zip(planned, csv.DictReader(stream), strict=True):
            if key(row) != case:
                raise ValueError("Different intervention or case order")
            decisions[case] = verify_counts(row, case, values[case])
            if not any((decisions[case][0], *decisions[case][1])):
                usual = values[replace(case, arm="combined")]
                if values[case]["sha256"] != usual["sha256"]:
                    raise ValueError(f"{case.key}: unmodified meal input did not reproduce the original world")
    return values, decisions


def outcome(case, observed, values, until):
    control = values[replace(case, arm="combined")]
    fields = [f"d{until}_{name}" for name in MAIN_ZONES] if until else list(MAIN_ZONES)
    diffs = tuple(exact(observed, field) - exact(control, field) for field in fields)
    if not until:
        return diffs, any(observed[x] > control[x] for x in ("plasma_tbr70", "plasma_tbr54", "rescues"))
    return diffs, None


def compile_days(plan, data):
    values, decisions = data
    groups = defaultdict(list)
    for case in decisions:
        groups[case.arm, case.scenario, case.policy].append(case)
    for (arm, scene, policy), cells in groups.items():
        meals = 2 if scene == "unannounced" else 3
        for day in range(7):
            observed = [values[case] for case in cells]
            comparisons = [outcome(case, item, values, day) for case, item in zip(cells, observed, strict=True)]
            changes = [decisions[c][1][day-1] if day else sum(decisions[c][1]) for c in cells]
            previous = [decisions[c][0] + (sum(decisions[c][1][:day-1]) if day else 0) for c in cells]
            n = meals * len(cells) * (1 if day else 6)
            result = dict(plan=plan, arm=arm, scenario=scene, policy=policy, day=day or "all",
                          n=len(cells), announcements=n, reduced=sum(changes),
                          fraction=float(Fraction(sum(changes), n)),
                          affected=sum(k > 0 for k in changes),
                          earlier=sum(k > 0 for k in previous),
                          prior_only=sum(a > 0 and b == 0 for a, b in zip(previous, changes, strict=True)))
            effects = [d for d, _ in comparisons]
            for i, name in enumerate(MAIN_ZONES):
                delta = [diff[i] for diff in effects]
                result[name+"_delta"] = fmean(delta)
                result[name+"_worse"] = sum(x < 0 if i == 0 else x > 0 for x in delta)
            result["any_sensor_worse"] = sum(t < 0 or l > 0 or v > 0 for t, l, v in effects)
            result["any_model_low_or_rescue_worse"] = None if day else sum(int(w) for _, w in comparisons)
            yield result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plans", nargs="+", choices=MEAL_PLANS, default=MEAL_PLANS)
    args = parser.parse_args()
    for plan in args.plans:
        rows = list(compile_days(plan, read(plan)))
        write_summary(RESULTS / "TA07" / f"{plan}-days.csv", rows)
        print(plan, len(rows), "paired scenario-day groups checked against the unchanged meal policy")
