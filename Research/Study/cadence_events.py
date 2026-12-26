"""Locate opportunities missed by the TA-05 two-review schedule and audit each causal prefix."""
import argparse
from collections import defaultdict
from dataclasses import replace
import gzip
from hashlib import sha256
from pathlib import Path
from statistics import fmean

from analyze import RESULTS, dataset
from cadence import paired
from campaign import BUILD, CADENCE, cases, write_summary
from metrics import DAY, START, parse

PREDICTIVE = ("adapt", "ablation", "combined")
NEXT_DAY = ("next_tir", "next_tbr70", "next_tbr54", "next_rescues")


def trace(root, plan, case, expected):
    if case.policy == "spaced":
        folder = "cadence"
    elif case.policy == "standard":
        if plan == "cadence":
            folder = "validation"
        elif case.arm == "combined":
            folder = "retrospective"
        else:
            folder = {"cadence-primary": "confirm", "cadence-transfer": "transfer"}[plan]
    else:
        raise ValueError(f"{case.key}: not a review schedule")
    raw = gzip.decompress((root / folder / "traces" / (case.key + ".csv.gz")).read_bytes())
    if sha256(raw).hexdigest() != expected["sha256"]:
        raise ValueError(f"Trace does not match the associated scored case {case.key}")
    return parse(raw)


def collect(plan, reference, cache=BUILD, root=RESULTS):
    if reference and plan != "cadence":
        raise ValueError("The reduced Trio comparison exists only in the new cohort")
    comparator = "trio" if reference else "combined"
    spaced = dataset(plan, comparator, root)
    daily = dataset(CADENCE[plan], comparator, root)
    output = []
    for case in cases(plan, ("trio",) if reference else PREDICTIVE):
        peer = replace(case, policy="standard")
        if spaced[case]["stimuli"] != daily[peer]["stimuli"]:
            raise ValueError(f"Different stimuli {case.key}")
        reduced_rows = trace(cache, plan, case, spaced[case])
        usual_rows = trace(cache, plan, peer, daily[peer])
        events, first = paired(reduced_rows, usual_rows)
        for event in events:
            day = event["day"]
            if any(event["next_" + field] != spaced[case][f"d{day + 1}_{field}"]
                   for field in ("tir", "tbr70", "tbr54")):
                raise ValueError("Day after review does not match source summary")
            output.append({
                "plan": plan, "arm": case.arm, "subject": case.subject, "seed": case.seed,
                "scenario": case.scenario, "first_divergence_h": first,
                "daily_review": usual_rows[START + DAY * day]["review"], **event
            })
    return output


def summarize(events):
    """Report actual decisions, then describe outcomes conditional on omitted decisions with no causal claim."""
    groups = defaultdict(list)
    for row in events:
        groups[(row["plan"], row["arm"], row["scenario"])].append(row)
    summary = []
    for (plan, arm, scenario), entries in groups.items():
        by_case = defaultdict(list)
        for entry in entries:
            by_case[(entry["subject"], entry["seed"])].append(entry)
        for group in by_case.values():
            if ([r["day"] for r in group] != [1, 2, 3, 4, 5]
                    or [r["scheduled"] for r in group] != [0, 1, 0, 1, 0]):
                raise ValueError("Incomplete review times")
            first = next((r["day"] * 24 for r in group if r["actionable_skip"]), None)
            if any(first != r["first_divergence_h"] for r in group):
                raise ValueError("First actionable missed occasion and divergence must coincide")
        skipped = [r for r in entries if not r["scheduled"]]
        actionable = [r for r in skipped if r["actionable_skip"]]
        blocked = [r for r in skipped if r["inspection"] in ("blocked", "limit")]
        other = [r for r in skipped if r["inspection"] in ("stable", "inadequate")]
        if len(skipped) != len(actionable) + len(blocked) + len(other):
            raise ValueError("Inconsistent classification of skipped occasions")
        result = {
            "plan": plan, "arm": arm, "scenario": scenario, "cases": len(by_case),
            "cases_identical": sum(g[0]["first_divergence_h"] is None for g in by_case.values()),
            "cases_diverged": sum(g[0]["first_divergence_h"] is not None for g in by_case.values()),
            **{f"first_{h}h": sum(g[0]["first_divergence_h"] == h for g in by_case.values()) for h in (24, 72, 120)},
            "spaced_edits": sum(r["actual"] in ("up", "down") for r in entries),
            "daily_edits": sum(r["daily_review"] in ("up", "down") for r in entries),
            "omitted": len(skipped), "omitted_no_action": len(other), "omitted_blocked": len(blocked),
            "omitted_actionable": len(actionable),
            "omitted_up": sum(r["inspection"] == "up" for r in actionable),
            "omitted_down": sum(r["inspection"] == "down" for r in actionable),
        }
        for kind, selection in (("after_actionable", actionable), ("after_blocked", blocked), ("after_other", other)):
            for field in NEXT_DAY:
                result[f"{kind}_{field[5:]}"] = fmean(r[field] for r in selection) if selection else None
        summary.append(result)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=CADENCE)
    parser.add_argument("--trio", action="store_true", help="Separate event audit of the optional original Trio schedule")
    parser.add_argument("--cache", type=Path, default=BUILD)
    parser.add_argument("--output", type=Path, default=RESULTS / "TA05")
    args = parser.parse_args()
    events = collect(args.plan, args.trio, args.cache)
    summaries = summarize(events)
    name = args.plan + ("-trio" if args.trio else "")
    args.output.mkdir(parents=True, exist_ok=True)
    write_summary(args.output / f"{name}-events.csv", events)
    write_summary(args.output / f"{name}-missed.csv", summaries)
    print(f"{name} | {len(events) // 5} schedule pairs | {len(events)} opportunities | "
          f"{sum(x['cases_identical'] for x in summaries)} identical trajectories excluding review markers")


if __name__ == "__main__":
    main()
