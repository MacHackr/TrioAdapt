"""TA-09b descriptive paired estimates. Early or short-notice requests are counted separately from edits."""
from __future__ import annotations

import argparse
import csv
from dataclasses import replace
import json
from pathlib import Path
import re

from campaign import write_atomic, write_summary
from inference import key, exact, estimate, RANDOM_STATE, REPLICATES
from notice import digest, CONTROLLERS, DIRECTIONS
from notice_audit import COUNTS, PLANS
from notice_report import aggregate_pairs, append_reference, check_limits, entries as prior_entries, OUTCOMES
from notice_runner import sources, ANCHOR as BASE, OUTPUT as ORIGINAL
from review_bound import OUTPUT, model
from timing_audit import POLICIES, MASKS, EXTRA, counts
from timing_runner import ANCHOR, manifest

DIGEST = re.compile("[0-9a-f]{64}")
NUMERIC = ("day", "locked", "early", "invited", "missed", *MASKS)
SCHEDULES = (("hybrid", "bound"), ("hybrid", "unlocked"), ("hybrid", "daily"),
             ("hybrid", "notice"), ("bound", "unlocked"))
STABLE = ("edits", "reviews_up", "reviews_down", "tir", "tbr70", "tbr54", "rescues")


def record(item, case, models):
    if key(item) != case:
        raise ValueError("Wrong order of TA-09b opportunities")
    row = {**item, **{k: int(item[k]) for k in NUMERIC}}
    if case.policy == "bound":
        if item["up"] or item["down"]:
            raise ValueError("Late bound must not receive the ranks")
    else:
        # The four evaluation cohorts have complete daily coverage; the trial audit checks this in the raw data.
        if case.policy != "hybrid" or row["early"] != int(not row["locked"] and any(
                int(item[k]) >= models[k]["threshold"] for k in DIRECTIONS)):
            raise ValueError("Different early rank decision")
    return row


def joined(case, trial, logs, daily):
    if key(trial) != case or case.policy not in POLICIES or not DIGEST.fullmatch(trial["sha256"]):
        raise ValueError("Wrong or missing timing arm")
    totals = counts(logs)
    if (trial["daily_sha256"] != daily["sha256"] or any(int(trial[k]) != v for k, v in totals.items())
            or totals["actionable"] != daily["edits"] or totals["locks"] != daily["locks"]
            or totals["blocked"] != daily["blocked"] or totals["missed"] or daily["coverage"] != 100
            or any(sum(r["actual"] == direction for r in logs) != daily["reviews_"+direction]
                   for direction in DIRECTIONS)):
        raise ValueError("Daily trajectory identity, events or invitations disagree")
    # Only five review annotations differ. Include common daily outcomes and reconstruct the actual review fields.
    fresh = {**daily, **totals, "sha256": trial["sha256"], "daily_sha256": trial["daily_sha256"]}
    for field in [k for k in fresh if k.startswith("reviews_")]:
        fresh[field] = sum(r["actual"] == field[8:] for r in logs)
    if sum(v for k, v in fresh.items() if k.startswith("reviews_")) != totals["invited"]:
        raise ValueError("Wrong number of attended events")
    return fresh


def entries(plan, root, binary):
    values = prior_entries(plan, ORIGINAL, BASE)
    models, _ = model()
    trials, ledger = root/f"{plan}-trials.csv", root/f"{plan}-events.csv"
    meta = json.loads((root/f"{plan}-manifest.json").read_bytes())
    spec = manifest(plan, binary)
    planned = [replace(c, policy=p) for c in sources(plan) for p in POLICIES]
    if meta != dict(**spec, runs=len(planned), trials_sha256=digest(trials.read_bytes()),
                    events_sha256=digest(ledger.read_bytes())):
        raise ValueError("Changed inputs or incomplete TA-09b results")
    with trials.open(newline="") as stream, ledger.open(newline="") as journal:
        logged = csv.DictReader(journal)
        for expected, line in zip(planned, csv.DictReader(stream), strict=True):
            group = [record(next(logged), expected, models) for _ in range(5)]
            daily = values[replace(expected, policy="daily")]
            if expected in values:
                raise ValueError("Repeated trial")
            values[expected] = joined(expected, line, group, daily)
            if expected.policy == "hybrid":
                pure, blended = values[replace(expected, policy="bound")], values[expected]
                if (any(pure[k] != blended[k] for k in EXTRA if k.startswith("lead_"))
                        or blended["invited"] != pure["invited"]+blended["advance_extra"]
                        or blended["short"] > pure["short"]):
                    raise ValueError("Inconsistent reachability or lead-time totals")
        if next(logged, None) is not None:
            raise ValueError("Unassigned review events")
    return values


def timing_limits(against, alone):
    if any(against[k]["equal"] != alone[k]["equal"] or against[k]["higher"] or against[k]["lower"]
           for k in STABLE):
        raise ValueError("Effect on physiology or actual edits in a timing-only comparison")
    requested = against["invited"]
    late = alone["short"]
    if alone["invited"]["lower"] or late["higher"]:
        raise ValueError("An early reservation cannot reduce total or add late requests versus the bound")
    return dict(passed=requested["difference"] < 0 and late["difference"] < 0,
                intervals=requested["hi"] < 0 and late["hi"] < 0,
                fewer_vs_unlocked=requested, fewer_short_vs_bound=late, extra_vs_bound=alone["invited"])


def compare(plan, values, trio):
    rows, assessments = [], []
    for arm in CONTROLLERS:
        selected = {}
        for left, right in ((("hybrid", "daily"),) if trio else SCHEDULES):
            peer = "trio" if trio else arm
            report = dict(arm=arm, policy=left, comparator=peer, against=right)
            for scene, pairs in aggregate_pairs(plan, values, arm, left, peer, right).items():
                stats = {}
                metrics = [k for k in (*COUNTS, *OUTCOMES) if not (trio and k == "locks")]
                if right == "bound":
                    metrics.extend(EXTRA)
                for name in metrics:
                    entry = estimate(pairs, [exact(p.left, name) for p in pairs], [exact(p.right, name) for p in pairs])
                    rows.append(dict(plan=plan, **report, scenario=scene, n=len(pairs), metric=name, **entry))
                    stats[name] = entry
                if not trio and any(stats[k]["equal"] != len(pairs) for k in STABLE):
                    raise ValueError("Changed feedback under a schedule with guaranteed daily events")
                selected[left, right, scene] = stats
        for direction in DIRECTIONS:
            if trio:
                outcome = check_limits(selected["hybrid", "daily", direction])
            else:
                outcome = timing_limits(selected["hybrid", "unlocked", direction], selected["hybrid", "bound", direction])
            assessments.append(dict(arm=arm, scenario=direction, **outcome))
    summary = {k: all(x["passed"] for x in assessments if x["arm"] == k) for k in CONTROLLERS}
    return rows, dict(plan=plan, scope="trio" if trio else "schedules", passed_both=summary,
                      bootstrap=dict(unit="profile", seed=RANDOM_STATE, n=REPLICATES), directions=assessments)


def report(plan, root, destination, binary, trio):
    values = entries(plan, root, binary)
    if trio:
        append_reference(plan, values)
    rows, summary = compare(plan, values, trio)
    prefix = plan+"-"+summary["scope"]
    destination.mkdir(parents=True, exist_ok=True)
    write_summary(destination/(prefix+".csv"), rows)
    write_atomic(destination/(prefix+".json"), (json.dumps(summary, indent=2, allow_nan=False, sort_keys=True)+"\n").encode())
    print(prefix, len(values), "histories", len(rows), "paired measures", summary["passed_both"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plans", nargs="+", choices=PLANS, default=PLANS)
    parser.add_argument("--root", type=Path, default=OUTPUT)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--binary", type=Path)
    parser.add_argument("--trio", action="store_true")
    args = parser.parse_args()
    if args.binary and (args.root.resolve() == OUTPUT.resolve() or args.output.resolve() == OUTPUT.resolve()):
        parser.error("Use separate measurement and analysis folders for a rebuild")
    executable = ANCHOR if not args.binary else digest(args.binary.read_bytes())
    for name in args.plans:
        report(name, args.root, args.output, executable, args.trio)
