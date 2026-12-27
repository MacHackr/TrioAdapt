"""TA-25. Compare the first controller with and without learning and against the original."""
from __future__ import annotations

import argparse
from dataclasses import replace
from itertools import product
from pathlib import Path

from analyze import RESULTS
from app_plasma import materialize
from campaign import cases
from exposure import digest, read, table
from learning_contrast import (ARMS, COMPONENTS, EVENTS, PAIRS, POLICIES, WINDOWS,
                               contrasts, measurements, require, summarize, verify_triplet)
from metrics import Case
from paired_evidence import evidence
from prefix_series import encode

PLANS = dict(primary=("TA01", 4), transfer=("TA03", 2), validation=("TA04", 1))
OUTPUT = RESULTS / "TA25"


def matched(plan):
    """Only direct TA-01 controllers in all three groups. Verify the matched TA-13 blocks first."""
    code, repeats = PLANS[plan]
    inputs, data, proofs = {}, {}, {}
    for methods in (ARMS[:2], ARMS[2:]):
        name = f"{plan}-{'-'.join(methods)}.csv"
        data.update(read(RESULTS, (Path(code)/name, cases(plan, methods)), inputs))
    for stage in ("controllers", "trio"):
        blocks, fingerprint = evidence(plan, stage)
        inputs[f"TA13/Measurements/{plan}-{stage}.json"] = fingerprint
        for anchor, detail in blocks.items():
            if anchor.arm not in ARMS:
                continue
            for record in detail["sources"]:
                key = replace(anchor, scenario=record["scenario"], policy=record["policy"])
                require(key not in proofs and (record["arm"], record["subject"], record["seed"])
                        == (key.arm, key.subject, key.seed), "Duplicate or mismatched TA-13 trial")
                proofs[key] = record
    require(len(data) == 8*repeats*30 and proofs.keys() == data.keys(), "Incomplete three-arm experiment")
    return data, proofs, inputs


def calculate(plan, dataset, proofs):
    repeats = PLANS[plan][1]
    units = sorted({(x.subject, x.seed) for x in dataset})
    require(len(units) == 8*repeats and len(dataset) == len(units)*30, "Missing or unexpected study units")
    require(dataset.keys() == proofs.keys(), "Unmatched baseline or input")
    rows = []
    values = {case: measurements(row) for case, row in dataset.items()}
    for (subject, seed), event, policy in product(units, EVENTS, POLICIES):
        keys = {(a, event_side): Case(a, subject, seed, event if event_side else "stable", policy)
                for a in ARMS for event_side in (True, False)}
        require(all(c in dataset for c in keys.values()), "Missing member of a matched comparison")
        verify_triplet({a: dataset[keys[a, True]] for a in ARMS}, {a: dataset[keys[a, False]] for a in ARMS},
                       {key: proofs[c] for key, c in keys.items()})
        for i, metric in WINDOWS:
            before = {a: values[keys[a, False]][i, metric] for a in ARMS}
            observed = {a: values[keys[a, True]][i, metric] for a in ARMS}
            if metric == "edits" and policy == "fixed":
                require(sum(before.values()) + sum(observed.values()) == 0, "Fixed profiles were edited")
            row = contrasts(observed, before)
            rows.append(dict(plan=plan, subject=subject, seed=seed, scenario=event, policy=policy,
                             day=i, metric=metric, **row))
    summaries, profiles = summarize(rows, repeats)
    groups = len(EVENTS)*len(POLICIES)*len(WINDOWS)
    require(len(rows) == groups*len(units) and len(profiles) == groups*8 and
            len(summaries) == groups*len(PAIRS)*len(COMPONENTS), "Lost contrasts in aggregation")
    return rows, profiles, summaries


def run(plan, write=False):
    data, proofs, inputs = matched(plan)
    cases, profiles, groups = calculate(plan, data, proofs)
    outputs = {plan+"-"+name+".csv": table(rows)
               for name, rows in (("cases", cases), ("profiles", profiles), ("groups", groups))}
    info = dict(plan=plan, histories=len(data), units=len(data)//30, cases=len(cases), profiles=len(profiles),
                groups=len(groups), inputs=inputs, outputs={k: digest(v) for k, v in outputs.items()})
    if write:
        OUTPUT.mkdir(exist_ok=True)
    for name, raw in outputs.items():
        materialize(raw, OUTPUT/name, write)
    materialize(encode(info), OUTPUT/(plan+".json"), write)
    print(f"{plan}: {len(data)} histories, {len(cases)} six-world comparisons, {len(groups)} summaries verified.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=(*PLANS, "all"))
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.plan == "all" and args.write:
        parser.error("Publish a single complete plan at a time")
    for plan in PLANS if args.plan == "all" else (args.plan,):
        run(plan, write=args.write)


if __name__ == "__main__":
    main()
