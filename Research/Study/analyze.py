"""Generate paired evidence from complete case summaries, preserving the original TA-01 contrasts."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from campaign import CADENCE, OFFSETS, ROOT, cases, write_atomic, write_summary
from inference import (MAIN_ZONES, MEASURES, RANDOM_STATE, REPLICATES, describe_timing,
                       estimate, event_horizon, exact, grouped, load)

RESULTS = ROOT / "Research/Results"
FORECAST_ARMS = ("reversible", "calibrated", "combined")
MAIN_PLANS = ("primary", "stress", "settings", "model", "transfer", "validation")
MEAL_ARMS = ("combined", "constant", "current", "memory")
MEAL_PLANS = ("coordination", "primary", "transfer", "validation", "stress")


def gate(groups):
    checks = []
    for scenario in ("up", "down"):
        for review in ("fixed", "standard"):
            group = groups[(scenario, review, "nominal")]
            for name in (*MAIN_ZONES, *(("edits",) if review == "standard" else ())):
                metric = group[name]
                if name == "tir":
                    meets = metric["difference"] >= 0
                    interval = metric["lo"] >= 0
                    contradicts = metric["hi"] < 0
                    rule = ">= 0"
                elif name == "edits":
                    meets = metric["difference"] < 0
                    interval = metric["hi"] < 0
                    contradicts = metric["lo"] >= 0
                    rule = "< 0"
                else:
                    meets = metric["difference"] <= 0
                    interval = metric["hi"] <= 0
                    contradicts = metric["lo"] > 0
                    rule = "<= 0"
                checks.append({
                    "scenario": scenario, "policy": review, "metric": name, "rule": rule,
                    "difference": metric["difference"], "lo": metric["lo"], "hi": metric["hi"],
                    "point_pass": meets,
                    "interval": "meets" if interval else "contradicts" if contradicts else "uncertain",
                })
    return {
        "point_pass": all(row["point_pass"] for row in checks),
        "interval_pass": all(row["interval"] == "meets" for row in checks),
        "checks": checks,
    }


def warnings(groups):
    """Keep simulated plasma and rescue increases distinct from the original 14 criteria."""
    signals = []
    for scenario in ("up", "down"):
        for policy in ("fixed", "standard"):
            group = groups[(scenario, policy, "nominal")]
            for name in ("plasma_tbr70", "plasma_tbr54", "rescues"):
                effect = group[name]
                signals.append(dict(scenario=scenario, policy=policy, metric=name,
                                    warning=effect["difference"] > 0, difference=effect["difference"],
                                    lo=effect["lo"], hi=effect["hi"]))
    return signals


def timing(scenario, group):
    if scenario == "stable":
        return {"false_shifts": sum(int(row["false_shift"]) for row in group)}
    horizon = event_horizon(scenario)
    if horizon is None:
        return {"shifts_without_global_change": sum(int(row["false_shift"]) for row in group)}
    impulse = scenario.startswith(("pulse", "brief"))
    result = {"detection": describe_timing(group, "response_h", horizon)}
    if impulse:
        result["return_all"] = describe_timing(group, "return_h", 144 - horizon)
        responded = [r for r in group if r["response_h"] is not None]
        result["return_responders"] = describe_timing(responded, "return_h", 144 - horizon)
        result["no_hit_but_off_by_10pct_at_end"] = sum(
            r["response_h"] is None and abs(r["final_relative"] - 1) > 0.10 + 1e-12 for r in group
        )
    return result


def compare(plan, values, left, right):
    groups = {}
    detail = []
    trends = []
    for group, pairs in grouped(plan, values, left, right).items():
        scenario, policy, option = group
        summary = {}
        x = [p.left for p in pairs]
        y = [p.right for p in pairs]
        heading = {
            "plan": plan, "left_arm": left, "right_arm": right,
            "scenario": scenario, "policy": policy, "option": option,
            "n_pairs": len(pairs), "n_subjects": len({p.subject for p in pairs}),
        }
        def measure(name, transform):
            stats = estimate(pairs, [transform(row) for row in x], [transform(row) for row in y])
            summary[name] = stats
            detail.append({**heading, "metric": name, **stats})
        for name in MEASURES:
            measure(name, lambda r: exact(r, name))
        measure("any_edit", lambda r: int(r["edits"] > 0))
        measure("any_rescue", lambda r: int(r["rescues"] > 0))
        measure("review_triggers", lambda r: int(r["edits"] + r["reviews_limit"] + r["reviews_blocked"]))
        measure("final_distance_from_baseline", lambda r: abs(r["final_relative"] - 1))
        if policy == "fixed":
            entry = {**heading, "time": {left: timing(scenario, x), right: timing(scenario, y)}}
            if entry["time"][left].get("detection"):
                horizon = entry["time"][left]["detection"]["horizon_h"]
                measure("restricted_response_h", lambda r: r["response_h"] if r["response_h"] is not None else horizon)
                for h in (24, 48, 72, 144):
                    if h <= horizon:
                        measure(f"hit{h}", lambda r: int(r[f"hit{h}"]))
            if event_horizon(scenario) is None:
                label = "false_shift" if scenario == "stable" else "shift_without_global_change"
                measure(label, lambda r: int(r["false_shift"]))
            if scenario.startswith(("pulse", "brief")):
                return_window = entry["time"][left]["return_all"]["horizon_h"]
                measure("restricted_return_all_h", lambda r: r["return_h"] if r["return_h"] is not None else return_window)
                measure("off_by_10pct_at_end", lambda r: int(abs(r["final_relative"] - 1) > 0.10 + 1e-12))
            trends.append(entry)
        groups[group] = summary
    report = {
        "plan": plan, "left": left, "right": right,
        "bootstrap": {"n": REPLICATES, "seed": RANDOM_STATE, "unit": "subject", "method": "paired percentile linear"},
        "gate": gate(groups) if plan in ("primary", "pilot", "transfer", "validation", "coordination", *OFFSETS) else None,
        "timing": trends,
    }
    if report["gate"] and (plan == "coordination" or plan in OFFSETS or left in MEAL_ARMS[1:]):
        report["warnings"] = warnings(groups)
    return detail, report


def meal_dataset(plan, left, right, root=RESULTS):
    if plan not in MEAL_PLANS or left not in MEAL_ARMS or right not in (*MEAL_ARMS, "trio"):
        raise ValueError(f"No {plan} comparison for meal coordination: {left} vs {right}")
    folder = root / "TA07"
    values = load(folder / f"{plan}-{'-'.join(MEAL_ARMS)}.csv", cases(plan, MEAL_ARMS))
    for arm in MEAL_ARMS[1:]:
        grouped(plan, values, arm, "combined")
    if plan != "coordination":
        earlier = dataset(plan, "trio" if right == "trio" else "combined", root, "combined")
        if any(earlier[c] != values[c] for c in cases(plan, ["combined"])):
            raise ValueError(f"{plan}: earlier combination differs from TA-04")
        if right == "trio":
            values.update({c: earlier[c] for c in cases(plan, ["trio"])})
    elif right == "trio":
        values.update(load(folder / f"{plan}-trio.csv", cases(plan, ["trio"])))
    return values


def dataset(plan, right, root=RESULTS, left="adapt"):
    if plan == "coordination" or left in MEAL_ARMS[1:] or right in MEAL_ARMS[1:]:
        return meal_dataset(plan, left, right, root)
    locations = {"pilot": "Pilot", "transfer": "TA03", "validation": "TA04", **dict.fromkeys(CADENCE, "TA05")}
    folder = root / locations.get(plan, "TA01")
    path = folder / ("selected.csv" if plan == "pilot" else f"{plan}-adapt-ablation.csv")
    values = load(path, cases(plan, ["adapt", "ablation"]))
    if left in FORECAST_ARMS or right in FORECAST_ARMS:
        if plan in CADENCE:
            values.update(load(folder / f"{plan}-combined.csv", cases(plan, ["combined"])))
        elif plan in MAIN_PLANS:
            extra = root / "TA04" / f"{plan}-{'-'.join(FORECAST_ARMS)}.csv"
            values.update(load(extra, cases(plan, FORECAST_ARMS)))
        else:
            raise ValueError(f"No forecast results for {plan}")
    if right == "trio":
        baseline = folder / ("reference.csv" if plan == "pilot" else f"{plan}-trio.csv")
        values.update(load(baseline, cases(plan, [right])))
    elif right in ("logarithmic", "sigmoid") and plan == "primary":
        values.update(load(root / "TA02" / f"primary-{right}.csv", cases(plan, [right])))
    elif right not in ("adapt", "ablation", *FORECAST_ARMS):
        raise ValueError(f"No {plan} comparison with {right}")
    if {left, right} - {c.arm for c in values}:
        raise ValueError("Selected arms missing from complete dataset")
    return values


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=("pilot", *MAIN_PLANS, "coordination"))
    predictive = ("adapt", "ablation", *FORECAST_ARMS, *MEAL_ARMS[1:])
    parser.add_argument("--arm", default="adapt", choices=predictive)
    parser.add_argument("--against", required=True, choices=("trio", "logarithmic", "sigmoid", *predictive))
    parser.add_argument("--data", type=Path, default=RESULTS)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.arm == args.against:
        parser.error("Choose different arms for a paired comparison")
    values = dataset(args.plan, args.against, args.data, args.arm)
    rows, report = compare(args.plan, values, args.arm, args.against)
    args.output.mkdir(exist_ok=True, parents=True)
    prefix = args.plan if args.arm == "adapt" else f"{args.plan}-{args.arm}"
    name = f"{prefix}-vs-{args.against}"
    write_summary(args.output / (name + ".csv"), rows)
    write_atomic(args.output / (name + ".json"),
                 (json.dumps(report, indent=2, allow_nan=False, sort_keys=True) + "\n").encode())
    print(name, len(rows), "paired measures")
    if result := report["gate"]:
        print("Point criteria met:", result["point_pass"], "All intervals meet criteria:", result["interval_pass"])
        for condition in result["checks"]:
            if not condition["point_pass"]:
                print("Failed", condition["scenario"], condition["policy"], condition["metric"], condition["difference"])


if __name__ == "__main__":
    main()
