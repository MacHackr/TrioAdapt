"""TA-09 descriptive paired effect estimates. Report invitations, missed edits and physiology separately."""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
from dataclasses import replace
from itertools import product
import json
import operator
from pathlib import Path

from analyze import dataset
from campaign import cases, write_atomic, write_summary
from inference import key, Pair, estimate, exact, MAIN_ZONES, REPLICATES, RANDOM_STATE
from metrics import Case, SCENARIOS
from notice import CONTROLLERS, DIRECTIONS, digest
from notice_audit import COUNTS, PLANS, POLICIES, checked
from notice_runner import ANCHOR, OUTPUT, controls, frozen, manifest, sources

NUMERIC = ("day", "up", "down", "insufficient", "locked", "forecast", "invited", "missed", "next_rescues")
FLOATS = ("next_tir", "next_tbr70", "next_tbr54")
CONTRASTS = (("notice", "daily"), ("notice", "unlocked"), ("notice", "spaced"),
             ("late", "notice"), ("late", "daily"))
OUTCOMES = (*MAIN_ZONES, "plasma_tir", "plasma_tbr70", "plasma_tbr54", "rescues", "edits",
            "reviews_up", "reviews_down", "reviews_blocked", "nadir", "d2_tir", "d2_tbr70", "d2_tbr54")
WARN = ("plasma_tbr70", "plasma_tbr54", "rescues")
GATE = {"invited": ("<", operator.lt), "edits": ("<", operator.lt), "tir": (">=", operator.ge),
        "tbr70": ("<=", operator.le), "tbr54": ("<=", operator.le)}


def event(row, case):
    if key(row) != case:
        raise ValueError("Mismatched or nonconsecutive logs")
    result = {**row, **{k: int(row[k]) for k in NUMERIC}, **{k: float(row[k]) for k in FLOATS}}
    scheduled = result["invitation"] != "omitted"
    if (result["invitation"] not in ("advance", "calendar", "short", "omitted")
            or result["potential"] not in ("up", "down", "stable", "inadequate", "limit", "blocked")
            or result["invited"] != int(scheduled)
            or result["actual"] != (result["potential"] if scheduled else "none")
            or result["missed"] != int(not scheduled and result["potential"] in DIRECTIONS)):
        raise ValueError("Unexpected invitation or review event")
    return result


def entries(plan, root, binary):
    trials, records = root/f"{plan}-trials.csv", root/f"{plan}-events.csv"
    meta = json.loads((root/f"{plan}-manifest.json").read_bytes())
    spec = manifest(plan, binary)
    planned = [replace(c, policy=p) for c in sources(plan) for p in POLICIES]
    if meta != dict(**spec, runs=len(planned), trials_sha256=digest(trials.read_bytes()),
                    events_sha256=digest(records.read_bytes())):
        raise ValueError("Changed inputs or incomplete TA-09 results")
    daily, spaced = controls(plan)
    values = {}
    with trials.open(newline="") as stream, records.open(newline="") as journal:
        logs = csv.DictReader(journal)
        for expected, raw in zip(planned, csv.DictReader(stream), strict=True):
            group = [event(next(logs), expected) for _ in range(5)]
            case, row = checked(raw, group)
            src = replace(case, policy="standard")
            if (case != expected or case in values or row["stimuli"] != daily[src]["stimuli"]
                    or (case.policy == "daily" and row["sha256"] != daily[src]["sha256"])
                    or (case.policy == "spaced" and src in spaced and row["sha256"] != spaced[src]["sha256"])):
                raise ValueError("Incomplete pairing or changed control trajectory")
            if any(row[f"d{x['day']+1}_{name}"] != x["next_"+name] for name in MAIN_ZONES for x in group):
                raise ValueError("Wrong day assigned to an event")
            values[case] = row
        if next(logs, None) is not None:
            raise ValueError("Unassigned event log")
    return values


def append_reference(plan, values):
    measured = dataset(plan, "trio", left="memory")
    for case in cases(plan, ("trio",)):
        if case.policy != "standard":
            continue
        row = measured[case]
        daily = replace(case, policy="daily")
        values[daily] = {**row, "opportunities": 5, "invited": 5, "calendar": 5, "advance": 0, "short": 0,
                         "without_edit": 5 - int(row["edits"]), "actionable": int(row["edits"]),
                         "missed": 0, "missed_up": 0, "missed_down": 0, "blocked": int(row["reviews_blocked"]),
                         "omitted_blocked": 0, "first_divergence_h": None}


def aggregate_pairs(plan, values, controller, left, other, right):
    groups = defaultdict(list)
    for source in sources(plan):
        if source.arm != controller:
            continue
        a, b = [values[replace(source, arm=k, policy=s)] for k, s in ((controller, left), (other, right))]
        if any(a[k] != b[k] for k in ("stimuli", "coverage", "plasma_coverage")):
            raise ValueError("Different exposure for compared conditions")
        groups[source.scenario].append(Pair(source.subject, source.seed, a, b))
    if set(groups) != set(SCENARIOS) or any(len({p.subject for p in group}) != 8 for group in groups.values()):
        raise ValueError("Incomplete cohort")
    return groups


def contrasts(trio):
    for controller in CONTROLLERS:
        if trio:
            yield controller, "notice", "trio", "daily"
        else:
            for a, b in CONTRASTS:
                yield controller, a, controller, b


def check_limits(stats):
    checks = []
    for metric, (symbol, good) in GATE.items():
        row = stats[metric]
        endpoints = [good(row[name], 0) for name in ("lo", "hi")]
        checks.append(dict(metric=metric, rule=symbol, passed=good(row["difference"], 0),
                           interval="meets" if all(endpoints) else "uncertain" if any(endpoints) else "contradicts",
                           **{name: row[name] for name in ("left", "right", "difference", "lo", "hi")}))
    warnings = [metric for metric in WARN if stats[metric]["difference"] > 0]
    return dict(passed=all(r["passed"] for r in checks), intervals=all(r["interval"] == "meets" for r in checks),
                increased=warnings, checks=checks)


def strict(pairs, stats):
    """Can the forecast add to the cooldown shortcut while preserving all actionable opportunities?"""
    return dict(fewer_invitations=stats["invited"]["difference"] < 0,
                no_missed=all(not p.left["missed"] for p in pairs),
                unchanged_edits=all(p.left["edits"] == p.right["edits"] for p in pairs),
                same_history=all(p.left["first_divergence_h"] is None and p.right["first_divergence_h"] is None
                                 for p in pairs))


def compare(plan, values, trio):
    rows, assessments = [], []
    for arm, left, peer, right in contrasts(trio):
        report = dict(arm=arm, policy=left, comparator=peer, against=right)
        for scene, pairs in aggregate_pairs(plan, values, arm, left, peer, right).items():
            stats = {}
            for name in (*COUNTS, *OUTCOMES):
                if peer == "trio" and name == "locks":
                    continue
                a = [exact(p.left, name) for p in pairs]
                b = [exact(p.right, name) for p in pairs]
                entry = estimate(pairs, a, b)
                stats[name] = entry
                rows.append(dict(plan=plan, **report, scenario=scene, n=len(pairs), metric=name, **entry))
            if scene in DIRECTIONS:
                if peer == "trio":
                    assessments.append(dict(**report, scenario=scene, **check_limits(stats)))
                elif (left, right) == ("notice", "unlocked"):
                    limits = strict(pairs, stats)
                    assessments.append(dict(**report, scenario=scene, passed=all(limits.values()), checks=limits))
    if len(assessments) != 4:
        raise ValueError("Missing or repeated directional assessments")
    summary = {k: all(row["passed"] for row in assessments if row["arm"] == k) for k in CONTROLLERS}
    return rows, dict(plan=plan, scope="trio" if trio else "schedules", passed_both=summary,
                      bootstrap=dict(unit="profile", seed=RANDOM_STATE, n=REPLICATES), directions=assessments)


def report(plan, root, output, binary, trio):
    frozen()
    values = entries(plan, root, binary)
    if trio:
        append_reference(plan, values)
    rows, summary = compare(plan, values, trio)
    prefix = plan+"-"+summary["scope"]
    output.mkdir(parents=True, exist_ok=True)
    write_summary(output/(prefix+".csv"), rows)
    write_atomic(output/(prefix+".json"), (json.dumps(summary, indent=2, allow_nan=False, sort_keys=True)+"\n").encode())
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
