"""Join the published TA-12 calendar certificates and the TA-13 first-decision identities for TA-20."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import replace
from itertools import product

from first_review import STATES, analysis, costs, first_day
from fork_runner import publish, table
from necessity import FULL, LENSES, TARGETS
from paired_evidence import evidence
from paired_time import DIRECTIONS, PULSES
from prefix import sha
from prefix_controls import signature
from prefix_series import encode
from regime_freeze import frozen
from schedule_analysis import archive, job, read
from schedule_cases import HERE, OUTPUT, PLANS, arms, conditions, original, predictions, validate_pair
from schedule_check import FIVE
from schedule_runner import DEST

REPORTS = OUTPUT.parent/"TA20"
COUNTS = dict(primary=384, transfer=192, validation=96, coordination=64, offset=96)
INPUTS = ("FIRST_REVIEW.md", "first_review.py", "first_review_report.py", "necessity.py",
          "schedule_analysis.py", "schedule_cases.py", "schedule_runner.py",
          "paired_evidence.py", "paired_runner.py", "paired_time.py", "paired_trace.py")


def join(c, direction, pulse, timing, masks, signs, prior):
    long = replace(c, scenario=direction)
    short = replace(c, scenario=pulse)
    source = {(s["scenario"], s["policy"]): s for s in timing["sources"]}
    splits = {s["policy"]: s for s in timing["forks"] if s["scenario"] == pulse}
    if set(splits) != {"fixed", "standard"} or len({s["common_72h"] for s in splits.values()}) != 1:
        raise ValueError("Both first-day histories must share the same prefix")
    for policy, fork in splits.items():
        if fork["sensor"] is None or not 1 <= fork["sensor"] < 288 or not fork["decision_at_return"]:
            raise ValueError("Missing or mistimed return certificate")
        for w in (long, short):
            row = prior[replace(w, policy=policy)]
            if source[w.scenario, policy]["sha256"] != row["sha256"]:
                raise ValueError("Different source in time and schedule comparisons")
    a, b = first_day(masks[long], masks[short])
    if len(signs[long] | signs[short]) != 1:
        raise ValueError("First decision sign varies across schedules or worlds")
    head = dict(arm=c.arm, subject=c.subject, seed=c.seed, direction=direction,
                firstAction=next(iter(signs[long])), common=splits["fixed"]["common_72h"],
                fixed=splits["fixed"]["decision_at_return"], standard=splits["standard"]["decision_at_return"])
    return (long, short), (a, b), head


def calculate(plan, target, response):
    if target not in TARGETS:
        raise ValueError("Unknown reference")
    prior = predictions(plan)
    masks = archive(plan, prior, response)
    signs = defaultdict(set)
    for row in read(DEST/(plan+".csv")):
        signs[job(row)].add(row["potential"][0])
    observations, proof = evidence(plan, "controllers")
    goals = prior if target == "own" else original(plan)
    rows = []
    for c, timing in observations.items():
        for direction, pulse in zip(DIRECTIONS, PULSES, strict=True):
            pair, schedules, base = join(c, direction, pulse, timing, masks, signs, prior)
            losses, edits = [], []
            for w, calendar in zip(pair, schedules, strict=True):
                key = w if target == "own" else replace(w, arm="trio")
                if goals[key]["stimuli"] != prior[w]["stimuli"]:
                    raise ValueError("Unpaired disturbances in target")
                _, outcome, actions = validate_pair(key, goals)
                if target == "own" and (outcome != calendar[FULL].loss or actions != calendar[FULL].executed.bit_count()):
                    raise ValueError("Missed the controller's daily endpoint")
                losses.append(outcome)
                edits.append(actions)
            for lens in LENSES:
                x, y = [costs(s, t, lens) for s, t in zip(schedules, losses, strict=True)]
                row = analysis(x, y, edits)
                if target == "own" and row["calendarMin"] is None:
                    raise ValueError("Daily schedules must remain feasible for the own target")
                if not (schedules[0][FULL].possible & 1) and row["firstStatus"] in ("incompatible", "extra"):
                    raise ValueError("An ineffective first choice cannot constrain minima")
                rows.append(dict(**base, goal=target, lens=lens, **row))
    if len(rows) != COUNTS[plan]*len(LENSES):
        raise ValueError("Incomplete paired review audit")
    return rows, proof, sha(encode({c.key: values for c, values in goals.items()}))


def summarize(rows):
    if not rows or len(set((x["subject"], x["seed"]) for x in rows)) != len(rows):
        raise ValueError("Empty group or duplicated pair")
    report = dict(pairs=len(rows), profiles=len(set(r["subject"] for r in rows)),
                  firstActive=sum(r["firstAction"] in (FIVE["up"], FIVE["down"]) for r in rows),
                  zeroTarget=sum(r["zeroTarget"] for r in rows))
    for k in ("known", "skip", "offer", "first", "calendar"):
        report[k+"Fewer"] = sum(bool(r[k+"FewerPlans"]) for r in rows)
        report[k+"Reach"] = sum(bool(r[k+"Plans"]) for r in rows)
        if k != "known":
            counts = Counter(r[k+"Status"] for r in rows)
            if set(counts)-set(STATES):
                raise ValueError("Unclassified pair")
            report.update({k+s.title(): counts[s] for s in STATES})
            extra = [r[k+"Extra"] for r in rows if r[k+"Extra"] is not None]
            report[k+"Additional"] = sum(extra) if extra else None
    return report


def group(plan, rows):
    result = []
    for label in conditions(plan):
        seed = {"offset-low": 9301, "offset-high": 9302}.get(label)
        index = defaultdict(list)
        for row in rows:
            if seed is None or row["seed"] == seed:
                index[row["arm"], row["direction"], row["lens"]].append(row)
        keys = list(product(arms(plan), DIRECTIONS, LENSES))
        expected = COUNTS[plan] // (len(arms(plan))*2*(2 if seed is not None else 1))
        if set(index) != set(keys) or any(len(v) != expected for v in index.values()):
            raise ValueError("Incomplete review stratum")
        for arm, direction, lens in keys:
            cells = index[arm, direction, lens]
            result.append(dict(group=label, arm=arm, direction=direction, lens=lens, goal=cells[0]["goal"],
                               **summarize(cells)))
    return result


def generate(plan, target, response):
    rows, prior, goals = calculate(plan, target, response)
    reports = group(plan, rows)
    name = plan+"-"+target
    data = {name+"-pairs.csv": table(rows), name+"-groups.csv": table(reports)}
    record = dict(plan=plan, target=target, pairs=COUNTS[plan], answers=len(rows), groups=len(reports),
                  comparisons=1024*len(rows), schedules=signature(DEST/(plan+".json")),
                  matched=prior, goal_sha256=goals, inputs={k: signature(HERE/k) for k in INPUTS},
                  outputs={k: sha(v) for k, v in data.items()})
    return {**data, name+".json": encode(record)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plans", nargs="+", choices=PLANS)
    parser.add_argument("--target", choices=TARGETS, required=True)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    response = frozen()
    if args.write:
        REPORTS.mkdir(exist_ok=True, parents=True)
    for plan in args.plans:
        files = generate(plan, args.target, response)
        for key, blob in files.items():
            if args.write:
                publish(REPORTS, key, blob)
            if (REPORTS/key).read_bytes() != blob:
                raise ValueError(f"{key}: changed results")
        print(plan, args.target, COUNTS[plan], "paired worlds,", len(files), "files verified", flush=True)


if __name__ == "__main__":
    main()
