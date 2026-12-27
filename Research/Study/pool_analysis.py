"""TA-21 fixed contrasts. Separate closed-loop outcomes from forecasts on a single shared history."""
from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import replace
from math import fsum
from pathlib import Path

from analyze import compare, gate, timing, warnings
from fork_runner import publish, table
from inference import MEASURES, RANDOM_STATE, REPLICATES, Pair, estimate, exact, event_horizon
from pool_math import EXPERTS, require
from pool_runner import OUTPUT, PLANS, design, encode, verify
from prefix import sha
from schedule_cases import original

REGULAR = ("primary", "transfer")
ARMS = (("pool", "equal"), ("pool", "adapt"))
WITH_TRIO = (("pool", "trio"), ("equal", "trio"))


def contrasts(plan, with_trio):
    require(plan in PLANS and plan != "pilot", "The pilot is a technical check only")
    if with_trio:
        require(plan in REGULAR, "No original for the new stimulus groups")
        return WITH_TRIO
    return ARMS


def pairs(plan, values, left, right):
    require((left, right) in ARMS+WITH_TRIO)
    groups = defaultdict(list)
    for task in design(plan):
        a, b = [values[replace(task, arm=who)] for who in (left, right)]
        require(a["stimuli"] == b["stimuli"] and a["coverage"] == b["coverage"] == 100)
        groups[task.scenario, task.policy, task.option].append(Pair(task.subject, task.seed, a, b))
    require(len(groups) == 10 and all(len(cells)*10 == PLANS[plan] for cells in groups.values()))
    return groups


def measurements(plan, left, right, grouped):
    """Use the TA-01 rational arithmetic, paired profile bootstrap and censoring in all four cohorts."""
    outcome, detail, trends = {}, [], []
    for key, sample in grouped.items():
        event, policy, option = key
        a, b = [p.left for p in sample], [p.right for p in sample]
        labels = dict(plan=plan, left_arm=left, right_arm=right, scenario=event, policy=policy, option=option,
                      n_pairs=len(sample), n_subjects=len({r.subject for r in sample}))
        metrics = {}

        def add(name, transform):
            stats = estimate(sample, list(map(transform, a)), list(map(transform, b)))
            metrics[name] = stats
            detail.append(dict(**labels, metric=name, **stats))

        for name in MEASURES:
            add(name, lambda x: exact(x, name))
        add("any_edit", lambda x: int(x["edits"] > 0))
        add("any_rescue", lambda x: int(x["rescues"] > 0))
        add("review_triggers", lambda x: int(x["edits"] + x["reviews_limit"] + x["reviews_blocked"]))
        add("final_distance_from_baseline", lambda x: abs(x["final_relative"] - 1))
        if policy == "fixed":
            trends.append(dict(**labels, time={left: timing(event, a), right: timing(event, b)}))
            horizon = event_horizon(event)
            if horizon is None:
                add("false_shift", lambda x: int(x["false_shift"]))
            else:
                add("restricted_response_h", lambda x: x["response_h"] if x["response_h"] is not None else horizon)
                for h in (24, 48, 72, 144):
                    if h <= horizon:
                        add("hit"+str(h), lambda x: int(x["hit"+str(h)]))
                if event.startswith("pulse"):
                    add("restricted_return_all_h", lambda x: x["return_h"] if x["return_h"] is not None else 144-horizon)
                    add("off_by_10pct_at_end", lambda x: int(abs(x["final_relative"] - 1) > .10+1e-12))
        outcome[key] = metrics
    receipt = dict(plan=plan, left=left, right=right,
                   bootstrap=dict(n=REPLICATES, seed=RANDOM_STATE, unit="subject", method="paired percentile linear"),
                   gate=gate(outcome), timing=trends)
    return detail, receipt, warnings(outcome)


def summarise(plan, values, left, right):
    detail, report, checks = measurements(plan, left, right, pairs(plan, values, left, right))
    if plan in REGULAR:
        # These plans are already known to the original evaluator. Demand exact agreement on all fields.
        independent = compare(plan, values, left, right)
        require((detail, report) == independent, "TA-01 report mismatch")
    report["warnings"] = checks
    return detail, report


def secondary(audits):
    """Do the learning objective and glucose results agree in sign? Count individual disagreements."""
    keys = ("subject", "seed", "scenario", "policy")
    selected = {tuple(row[k] for k in keys): row for row in audits if row["arm"] == "pool"}
    require(2*len(selected) == len(audits))
    return selected


def compatibility(plan, values, audits):
    scores = secondary(audits)
    output = []
    for (event, policy, _), cells in pairs(plan, values, "pool", "equal").items():
        group = [scores[p.subject, p.seed, event, policy] for p in cells]
        hours = sum(r["hours"] for r in group)
        auxiliary = [r["loss"] < r["uniform"] for r in group]
        worse = [x.left["tir"] < x.right["tir"] or x.left["tbr70"] > x.right["tbr70"]
                 or x.left["tbr54"] > x.right["tbr54"] for x in cells]
        edits = [x.left["edits"] < x.right["edits"] for x in cells]
        output.append(dict(plan=plan, scenario=event, policy=policy, trials=len(group), hours=hours,
                           segments=sum(r["segments"] for r in group),
                           **{key: fsum(r[key] for r in group) for key in ("loss", "uniform", "bound", "bestPath")},
                           lowerLoss=sum(auxiliary), anyWorse=sum(worse), fewerEdits=sum(edits),
                           lowerLossAndWorse=sum(x and y for x, y in zip(auxiliary, worse, strict=True)),
                           lowerLossAndFewerWithoutWorse=sum(x and y and not z for x, y, z in
                                                            zip(auxiliary, edits, worse, strict=True)),
                           **{"avg_"+k: fsum(r["hours"]*r["avg_"+k] for r in group)/hours for k in EXPERTS}))
    return output


def reports(plan, with_trio):
    comparisons = contrasts(plan, with_trio)
    values, audit = verify(plan)
    inputs = {n: sha((Path(__file__).parent/n).read_bytes())
              for n in ("pool_analysis.py", "analyze.py", "inference.py", "pool_runner.py")}
    inputs["measurements"] = sha((OUTPUT/(plan+".json")).read_bytes())
    if with_trio:
        reference = original(plan)
        values.update(reference)
        inputs["trio"] = sha(encode([v["sha256"] for v in reference.values()]))
    files = {}
    if not with_trio:
        files[plan+"-agreement.csv"] = table(compatibility(plan, values, audit))
    for left, right in comparisons:
        detail, report = summarise(plan, values, left, right)
        name = f"{plan}-{left}-vs-{right}"
        files[name+".csv"] = table(detail)
        files[name+".json"] = encode(report)
        checks = report["gate"]["checks"]
        print(name, sum(x["point_pass"] for x in checks), "points",
              sum(x["interval"] == "meets" for x in checks), "supported", flush=True)
    label = plan+("-trio" if with_trio else "-controllers")+".json"
    files[label] = encode(dict(plan=plan, inputs=inputs, outputs={n: sha(b) for n, b in files.items()}))
    return files


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=(*REGULAR, "freshS", "freshH"))
    parser.add_argument("--trio", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    output = OUTPUT/"Analysis"
    if args.write:
        output.mkdir(exist_ok=True)
    for name, data in reports(args.plan, args.trio).items():
        if args.write:
            publish(output, name, data)
        require((output/name).read_bytes() == data, f"TA-21 comparison changed: {name}")
