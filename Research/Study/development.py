"""TA-04 exploratory comparisons for development profiles only."""
import argparse
from collections import defaultdict
from pathlib import Path
from statistics import fmean

from campaign import ROOT, cases, write_summary
from inference import describe_timing, event_horizon, grouped, load

ARMS = ("adapt", "reversible", "calibrated", "combined")
BASENAME = "development-" + "-".join(ARMS) + ".csv"
DESTINATION = ROOT / "Research/Results/Forecast"
QUANTITIES = ("tir", "tbr70", "tbr54", "plasma_tir", "plasma_tbr70", "plasma_tbr54", "rescues", "episodes70",
              "edits", "reviews_blocked", "reviews_inadequate", "d2_tir", "d2_tbr70", "d2_tbr54", "coverage")


def summarize(table):
    data = load(table, cases("development", ARMS))
    for arm in ARMS[1:]:
        grouped("development", data, arm, "adapt")
    cells = defaultdict(list)
    for case in cases("development", ARMS):
        family = "simglucose" if case.subject in (1, 2) else "hovorka"
        cells[(family, case.scenario, case.policy, case.arm)].append(data[case])
    results = []
    for (family, scenario, policy, arm), records in sorted(cells.items()):
        row = dict(family=family, scenario=scenario, policy=policy, arm=arm, pairs=len(records))
        for name in QUANTITIES:
            row[name] = fmean(r[name] for r in records)
        row["worst_tbr70"] = max(x["tbr70"] for x in records)
        row["lowest_nadir"] = min(x["nadir"] for x in records)
        row["events"] = row["restricted_h"] = None
        row["return_events"] = row["return_restricted_h"] = None
        row["nonglobal_shifts"] = None
        if policy == "fixed":
            if horizon := event_horizon(scenario):
                stats = describe_timing(records, "response_h", horizon)
                row["events"] = stats["events"]
                row["restricted_h"] = stats["restricted_mean"]
                if scenario.startswith(("pulse", "brief")):
                    returned = describe_timing(records, "return_h", 144 - horizon)
                    row["return_events"] = returned["events"]
                    row["return_restricted_h"] = returned["restricted_mean"]
            else:
                row["nonglobal_shifts"] = sum(x["false_shift"] for x in records)
        results.append(row)
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--table", type=Path, default=DESTINATION / BASENAME)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    rows = summarize(args.table)
    write_summary(args.output / "development-summary.csv", rows)
    print(f"{len(rows)} development summaries, all four arms paired")
