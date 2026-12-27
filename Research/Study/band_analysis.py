"""TA-22. Separate delayed calibration, intervention counts and paired closed-loop outcomes."""
from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import replace
from math import fsum
from pathlib import Path

from analyze import RESULTS, compare
from band_check import BINS, BLOCKS, TOTALS
from band_math import require
from band_runner import OUTPUT, PLANS, design, encode, verify
from campaign import cases
from fork_runner import publish, table
from inference import Pair, load
from pool_analysis import measurements
from prefix import sha

REGULAR = ("primary", "transfer", "stress")
WITH_TRIO = (("onlineBand", "trio"), ("staticBand", "trio"))
CONTRASTS = (("onlineBand", "staticBand"), ("onlineBand", "adapt"))
SCORES = ("lowerLoss", "middleLoss", "upperLoss")
FROZEN = ("fixedLowerLoss", "fixedMiddleLoss", "fixedUpperLoss")


def contrasts(plan, with_trio):
    require(plan in PLANS and plan != "pilot", "The pilot is strictly technical")
    if with_trio:
        require(plan in REGULAR, "No original for the new stimulus groups")
        return WITH_TRIO
    return CONTRASTS


def pairs(plan, values, left, right):
    require((left, right) in CONTRASTS+WITH_TRIO)
    groups = defaultdict(list)
    for task in design(plan):
        a, b = [values[replace(task, arm=who)] for who in (left, right)]
        require(a["stimuli"] == b["stimuli"] and a["coverage"] == b["coverage"])
        require(task.scenario == "gap" or a["coverage"] == 100)
        groups[task.scenario, task.policy, task.option].append(Pair(task.subject, task.seed, a, b))
    width = 16 if plan == "stress" else 10
    require(len(groups) == width and all(len(sample)*width == PLANS[plan] for sample in groups.values()))
    return groups


def summarise(plan, values, left, right):
    grouped = pairs(plan, values, left, right)
    if plan == "stress":
        detail, report = compare(plan, values, left, right)
        require(report["gate"] is None and len(report["timing"]) == 16)
        return detail, report
    detail, report, checks = measurements(plan, left, right, grouped)
    if plan in REGULAR:
        # The original evaluator already knows these profiles and designs.
        require((detail, report) == compare(plan, values, left, right), "TA-01 report mismatch")
    report["warnings"] = checks
    return detail, report


def stratum_totals(plan, reports, cells):
    """Keep the original denominators, event and policy rather than averaging rates of unequal cells."""
    counts, grouping = defaultdict(list), defaultdict(list)
    for r in reports:
        counts[r["arm"], r["scenario"], r["policy"]].append(r)
    for r in cells:
        grouping[r["arm"], r["scenario"], r["policy"], r["steps"], r["event"]].append(r)
    require(len(grouping) == len(counts)*4 and len(cells) == 4*len(reports))
    search, forecast = [], []
    for (arm, event, policy), rows in counts.items():
        search.append(dict(plan=plan, arm=arm, scenario=event, policy=policy, trials=len(rows),
                           **{key: sum(r[key] for r in rows) for key in TOTALS+BINS+BLOCKS}))
    for (arm, event, policy, horizon, context), rows in grouping.items():
        require(len(rows) == len(counts[arm, event, policy]))
        names = ("issued", "pending", "dropped", "crossed", "scored", "below", "underMiddle", "above",
                 "fixedBelow", "fixedUnderMiddle", "fixedAbove")
        n = sum(r["scored"] for r in rows)
        scores = {k: fsum(r[k] for r in rows) for k in SCORES+FROZEN}
        forecast.append(dict(plan=plan, arm=arm, scenario=event, policy=policy, horizonMinutes=horizon*5,
                             recentEvent=int(context), trials=len(rows),
                             **{k: sum(r[k] for r in rows) for k in names},
                             **scores, meanPinball=fsum(scores[k] for k in SCORES)/(3*n) if n else None,
                             fixedMeanPinball=fsum(scores[k] for k in FROZEN)/(3*n) if n else None,
                             maxAbsolute=max(r["maxAbsolute"] for r in rows), limit=1805+9*(horizon+1)))
    return search, forecast


def agreement(plan, values, cells):
    """Descriptive check, not an additional efficacy gate. Compare both losses on the online stream."""
    index = defaultdict(list)
    for c in cells:
        if c["arm"] == "onlineBand":
            index[c["subject"], c["seed"], c["scenario"], c["policy"]].append(c)
    require(len(index) == PLANS[plan])
    groups = []
    for (event, policy, _), sample in pairs(plan, values, *CONTRASTS[0]).items():
        records = [index[p.subject, p.seed, event, policy] for p in sample]
        require(all(len(s) == 4 for s in records))
        def totals(names):
            return [fsum(c[k] for c in record for k in names) for record in records]
        a, b = totals(SCORES), totals(FROZEN)
        better = [x < y for x, y in zip(a, b, strict=True)]
        worse = [x.left["tir"] < x.right["tir"] or x.left["tbr70"] > x.right["tbr70"]
                 or x.left["tbr54"] > x.right["tbr54"] for x in sample]
        fewer = [x.left["edits"] < x.right["edits"] for x in sample]
        groups.append(dict(plan=plan, scenario=event, policy=policy, trials=len(sample),
                           scored=sum(c["scored"] for s in records for c in s),
                           loss=fsum(a), fixed=fsum(b), lowerLoss=sum(better), anyWorse=sum(worse), fewerEdits=sum(fewer),
                           lowerLossAndWorse=sum(j and k for j, k in zip(better, worse, strict=True)),
                           lowerLossAndFewerWithoutWorse=sum(j and k and not l for j, k, l in
                                                            zip(better, fewer, worse, strict=True))))
    return groups


def reports(plan, with_trio):
    comparisons = contrasts(plan, with_trio)
    values, audit, cells = verify(plan)
    inputs = {n: sha((Path(__file__).parent/n).read_bytes())
              for n in ("band_analysis.py", "analyze.py", "inference.py", "band_runner.py", "pool_analysis.py")}
    inputs["measurements"] = sha((OUTPUT/(plan+".json")).read_bytes())
    files = {}
    if with_trio:
        folder = "TA03" if plan == "transfer" else "TA01"
        source = RESULTS/folder/(plan+"-trio.csv")
        reference = load(source, cases(plan, ["trio"]))
        values.update(reference)
        inputs["trio"] = sha(source.read_bytes())
    else:
        search, forecast = stratum_totals(plan, audit, cells)
        files[plan+"-agreement.csv"] = table(agreement(plan, values, cells))
        files[plan+"-search.csv"] = table(search)
        files[plan+"-forecast.csv"] = table(forecast)
    for left, right in comparisons:
        detail, report = summarise(plan, values, left, right)
        name = f"{plan}-{left}-vs-{right}"
        files[name+".csv"] = table(detail)
        files[name+".json"] = encode(report)
        if report["gate"] is not None:
            checks = report["gate"]["checks"]
            print(name, sum(x["point_pass"] for x in checks), "points",
                  sum(x["interval"] == "meets" for x in checks), "supported", flush=True)
        else:
            print(name, len(report["timing"]), "fixed-only stress experiments", flush=True)
    label = plan+("-trio" if with_trio else "-controllers")+".json"
    files[label] = encode(dict(plan=plan, inputs=inputs, outputs={n: sha(b) for n, b in files.items()}))
    return files


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=(*REGULAR, "freshS", "freshH"))
    parser.add_argument("--trio", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    target = OUTPUT/"Analysis"
    if args.write:
        target.mkdir(parents=True, exist_ok=True)
    for name, data in reports(args.plan, args.trio).items():
        if args.write:
            publish(target, name, data)
        else:
            require((target/name).read_bytes() == data, f"Changed output {name}")
