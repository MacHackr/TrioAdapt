"""TA-04 paired 2x2 contrasts. Compute all effects before averaging seeds or profiles."""
import argparse
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

from analyze import FORECAST_ARMS, MAIN_PLANS, RESULTS, dataset
from campaign import write_summary
from inference import MAIN_ZONES, estimate, event_horizon, exact, grouped
from metrics import Case, HOUR

MEASURES = (*MAIN_ZONES, *("plasma_" + z for z in MAIN_ZONES), "edits", "rescues",
            *("d2_" + z for z in MAIN_ZONES))
CONTRASTS = ("return", "forecast", "interaction", "total")


def contrasts(a, b, c, d):
    a, b, c, d = (Fraction(value) for value in (a, b, c, d))
    terms = {
        "return": ((b + d) / 2, (a + c) / 2),
        "forecast": ((c + d) / 2, (a + b) / 2),
        "interaction": (d - b, c - a),
        "total": (d, a),
    }
    if sum(terms[k][0] - terms[k][1] for k in ("return", "forecast")) != d - a:
        raise ArithmeticError("Component effects do not reconstruct the total")
    return terms


def value(row, metric, scenario):
    if metric.startswith("restricted"):
        event = event_horizon(scenario)
        if event is None:
            raise ValueError("No restricted duration for this scenario")
        if metric == "restricted_response_h":
            key, limit = "response_h", event
        elif metric == "restricted_return_all_h" and scenario.startswith(("brief", "pulse")):
            key, limit = "return_h", 144 - event
        else:
            raise ValueError("Unexpected time metric")
        hours = row[key] if row[key] is not None else limit
        return Fraction(round(hours * HOUR), HOUR)
    return exact(row, metric)


def report(plan, rows):
    groups = grouped(plan, rows, "combined", "adapt")
    for arm in ("calibrated", "reversible"):
        grouped(plan, rows, arm, "adapt")
    output = []
    for (scenario, policy, option), pairs in groups.items():
        fields = list(MEASURES)
        if policy == "fixed" and event_horizon(scenario) is not None:
            fields.append("restricted_response_h")
            if scenario.startswith(("brief", "pulse")):
                fields.append("restricted_return_all_h")
        quartets = []
        for pair in pairs:
            a = Case("adapt", pair.subject, pair.seed, scenario, policy, option)
            quartets.append([pair.right, *(rows[replace(a, arm=arm)] for arm in FORECAST_ARMS)])
        for metric in fields:
            matrix = [contrasts(*(value(r, metric, scenario) for r in quartet)) for quartet in quartets]
            for name in CONTRASTS:
                left, right = zip(*(m[name] for m in matrix), strict=True)
                output.append({
                    "plan": plan, "scenario": scenario, "policy": policy, "option": option,
                    "n_quartets": len(pairs), "n_subjects": len({p.subject for p in pairs}),
                    "metric": metric, "contrast": name, **estimate(pairs, left, right)
                })
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=MAIN_PLANS)
    parser.add_argument("--data", type=Path, default=RESULTS)
    parser.add_argument("--output", type=Path, default=RESULTS / "TA04")
    args = parser.parse_args()
    table = report(args.plan, dataset(args.plan, "combined", args.data))
    args.output.mkdir(parents=True, exist_ok=True)
    write_summary(args.output / f"{args.plan}-factorial.csv", table)
    print(f"{args.plan} | {len(table)} paired contrasts")


if __name__ == "__main__":
    main()
