"""TA-05 complete paired worlds under two versus five review opportunities."""
import argparse
from collections import defaultdict
from dataclasses import replace
import json
from pathlib import Path

from analyze import RESULTS, dataset
from campaign import CADENCE, cases, write_atomic, write_summary
from inference import DAILY, MAIN_ZONES, Pair, RANDOM_STATE, REPLICATES, estimate, exact

PRIMARY = (*MAIN_ZONES, "edits")
WARNINGS = ("plasma_tbr70", "plasma_tbr54", "rescues")
METRICS = (*PRIMARY, *WARNINGS, "plasma_tir", "episodes70", "episodes54", "longest_low_min",
           "nadir", "reviews_blocked", "reviews_limit", *DAILY)


def contrasts(plan, reference):
    if reference:
        # Only the new group has a second set of original Trio simulations.
        comparisons = [("combined", "trio", "standard"), ("adapt", "trio", "standard")]
        if plan == "cadence":
            comparisons += [("combined", "trio", "spaced"), ("trio", "trio", "standard")]
        return comparisons
    return [(arm, arm, "standard") for arm in ("combined", "adapt", "ablation")] + [
        ("combined", "ablation", "spaced"), ("combined", "adapt", "spaced")]


def evaluate(results):
    checks, warnings = [], []
    for scenario in ("up", "down"):
        for metric in PRIMARY:
            stats = results[scenario, metric]
            delta, lo, hi = stats["difference"], stats["lo"], stats["hi"]
            if metric == "tir":
                rule, point, passed, failed = ">= 0", delta >= 0, lo >= 0, hi < 0
            elif metric == "edits":
                rule, point, passed, failed = "< 0", delta < 0, hi < 0, lo >= 0
            else:
                rule, point, passed, failed = "<= 0", delta <= 0, hi <= 0, lo > 0
            checks.append({"scenario": scenario, "metric": metric, "rule": rule, "difference": delta, "lo": lo, "hi": hi,
                           "point_pass": point, "interval": "meets" if passed else "contradicts" if failed else "uncertain"})
        for metric in WARNINGS:
            stats = results[scenario, metric]
            if stats["difference"] > 0:
                warnings.append({"scenario": scenario, "metric": metric,
                                 **{k: stats[k] for k in ("difference", "lo", "hi")}})
    return {"point_pass": all(row["point_pass"] for row in checks),
            "interval_pass": all(row["interval"] == "meets" for row in checks),
            "checks": checks, "warnings": warnings}


def compare(plan, values, left, right, schedule):
    by_scenario = defaultdict(list)
    for case in cases(plan, [left]):
        counterpart = replace(case, arm=right, policy=schedule)
        x, y = values[case], values[counterpart]
        if x["stimuli"] != y["stimuli"] or x["coverage"] != y["coverage"]:
            raise ValueError(f"{case.key}: missing common exposure with {counterpart.key}")
        by_scenario[case.scenario].append(Pair(case.subject, case.seed, x, y))
    header = {"plan": plan, "left_arm": left, "left_policy": "spaced", "right_arm": right, "right_policy": schedule}
    detailed, results = [], {}
    for scenario, pairs in by_scenario.items():
        for metric in METRICS + ("any_edit", "any_rescue"):
            def transform(row):
                if metric in ("any_edit", "any_rescue"):
                    return int(row["edits" if metric == "any_edit" else "rescues"] > 0)
                return exact(row, metric)
            stats = estimate(pairs, [transform(p.left) for p in pairs], [transform(p.right) for p in pairs])
            results[scenario, metric] = stats
            detailed.append({**header, "scenario": scenario, "n_pairs": len(pairs),
                             "n_subjects": len({p.subject for p in pairs}), "metric": metric, **stats})
    main = plan == "cadence" and (left, right, schedule) == ("combined", "trio", "standard")
    return detailed, {**header, "main_comparison": main, **evaluate(results)}


def report(plan, reference, root=RESULTS):
    needs_reduced_trio = reference and plan == "cadence"
    reduced = dataset(plan, "trio" if needs_reduced_trio else "combined", root, "combined")
    standard = dataset(CADENCE[plan], "trio" if reference else "combined", root, "combined")
    series, decisions = [], []
    values = reduced | standard
    for comparison in contrasts(plan, reference):
        table, decision = compare(plan, values, *comparison)
        series.extend(table)
        decisions.append(decision)
    return series, {"plan": plan, "exploratory": plan != "cadence",
                    "bootstrap": {"n": REPLICATES, "seed": RANDOM_STATE, "unit": "subject"},
                    "comparisons": decisions}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=CADENCE)
    parser.add_argument("--trio", action="store_true", help="Compare with the complete original reference only")
    parser.add_argument("--data", type=Path, default=RESULTS)
    parser.add_argument("--output", type=Path, default=RESULTS / "TA05")
    args = parser.parse_args()
    table, audit = report(args.plan, args.trio, args.data)
    name = f"{args.plan}-" + ("reference" if args.trio else "predictive")
    args.output.mkdir(parents=True, exist_ok=True)
    write_summary(args.output / (name + ".csv"), table)
    write_atomic(args.output / (name + ".json"), (json.dumps(audit, indent=2, sort_keys=True, allow_nan=False) + "\n").encode())
    for item in audit["comparisons"]:
        hits = sum(x["point_pass"] for x in item["checks"])
        print(name, item["left_arm"], item["right_arm"], item["right_policy"],
              f"{hits}/8 point criteria, {len(item['warnings'])} warning signals")


if __name__ == "__main__":
    main()
