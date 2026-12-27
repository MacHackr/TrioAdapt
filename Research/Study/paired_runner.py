"""TA-13 per-case clock and level measurements from complete, immutable synthetic experiments."""
from __future__ import annotations

import argparse
from dataclasses import replace
import gzip
from pathlib import Path
from time import monotonic

from campaign import BUILD, cases
from fork_runner import publish, table
from offset_check import ARMS as OFFSETS
from paired_time import DIRECTIONS, EVENTS, PULSES, blocks, factor_times, locations
from paired_trace import CELLS, POLICIES, Trace, common, fork, intervention
from prefix import HEADER, sha
from prefix_controls import signature
from prefix_series import encode
from regime_reference import ordered
from schedule_cases import DYNAMIC, HERE, PLANS, arms, original, predictions
from sensor_runner import unpack

DEST = HERE.parent/"Results/TA13"
STAGES = ("controllers", "trio", "dynamic")
FILES = {"sources": 10, "forks": 4, "reviews": 2, "factors": 4, "distances": 24, "blocks": 96}
OLDER = {"primary": "confirm", "transfer": "transfer", "validation": "validation"}
BASELINES = {"primary": "confirm", "transfer": "transfer-reference", "validation": "validation",
             "coordination": "coordination-reference", "offset": "offset-reference"}


def methods(plan, stage):
    if plan not in PLANS or stage not in STAGES or (stage == "dynamic" and plan != "primary"):
        raise ValueError(f"{plan}/{stage}: the planned comparison does not exist")
    return {"controllers": arms(plan), "trio": ("trio",), "dynamic": DYNAMIC}[stage]


def matrix(plan, stage):
    active = methods(plan, stage)
    data = predictions(plan) if stage == "controllers" else original(plan, dynamic=stage == "dynamic")
    needed = cases(plan, active)
    prior = {c: data[c] for c in needed}
    units = [c for c in needed if (c.scenario, c.policy) == ("stable", "fixed")]
    if (len(units)*len(CELLS) != len(prior)
            or set(prior) != {replace(c, scenario=s, policy=p) for c in units for s, p in CELLS}):
        raise ValueError("Incomplete ten-world experiment")
    return units, prior


def manifest(plan, stage, prior):
    files = ("PAIRED_TIME.md", "paired_runner.py", "paired_trace.py", "paired_time.py", "metrics.py",
             "cadence.py", "inference.py", "campaign.py", "prefix.py", "schedule_cases.py")
    raw = {c.key: row["sha256"] for c, row in prior.items()}
    return dict(plan=plan, stage=stage, arms=list(methods(plan, stage)), histories=len(prior),
                raw_sha256=sha(encode(raw)), scored_sha256=sha(encode({c.key: r for c, r in prior.items()})),
                inputs={name: signature(HERE/name) for name in files})


def component(bundle, names, arm):
    raw, receipt = unpack(bundle)
    parts = raw.split(HEADER)
    if not receipt or len(parts) != len(names)+1 or parts[0] or arm not in names:
        raise ValueError("Wrong number of histories in the archived bundle")
    return HEADER+parts[1+names.index(arm)]


def fetch(plan, c, cache):
    if c.arm == "trio":
        folder = BASELINES[plan]
    elif c.arm in DYNAMIC:
        if plan != "primary":
            raise ValueError("Unregistered dynamic controller group")
        folder = "dynamic" if c.arm == "logarithmic" else "sigmoid"
    elif plan == "offset":
        packet = cache/"offset"/"predictors"/(replace(c, arm=OFFSETS[0]).key+".gz")
        return component(packet.read_bytes(), OFFSETS, c.arm)
    elif c.arm in ("adapt", "ablation"):
        folder = OLDER[plan]
    else:
        names = ordered(plan)
        packet = cache/"regime-reference"/plan/(replace(c, arm=names[0]).key+".gz")
        return component(packet.read_bytes(), names, c.arm)
    return gzip.decompress((cache/folder/"traces"/(c.key+".csv.gz")).read_bytes())


def rows_for(c, raw, prior):
    group = dict(arm=c.arm, subject=c.subject, seed=c.seed)
    traces = {}
    for task, rule in CELLS:
        target = replace(c, scenario=task, policy=rule)
        traces[task, rule] = Trace.load(target, raw[target], prior[target])
    proof = common(traces)
    results = {name: [] for name in FILES}
    for task, rule in CELLS:
        row = prior[replace(c, scenario=task, policy=rule)]
        results["sources"].append(dict(**group, scenario=task, policy=rule, **proof,
                                       sha256=row["sha256"], stimuli=row["stimuli"]))
    for direction, pulse in zip(DIRECTIONS, PULSES, strict=True):
        for rule in POLICIES:
            first = fork(traces[direction, rule], traces[pulse, rule])
            results["forks"].append(dict(**group, scenario=pulse, policy=rule, **first))
        outcome = intervention(traces[pulse, "standard"], traces[pulse, "fixed"])
        results["reviews"].append(dict(**group, scenario=pulse, **outcome))
    stable = traces["stable", "fixed"].observed
    for task in EVENTS:
        changed = traces[task, "fixed"].observed
        state = prior[replace(c, scenario=task, policy="fixed")]
        times = factor_times(task, changed, stable, state)
        results["factors"].append(dict(**group, scenario=task, **times))
        for fn, key in ((locations(task, changed, stable), "distances"), (blocks(changed, stable), "blocks")):
            results[key].extend(dict(**group, scenario=task, **event) for event in fn)
    if any(len(results[k]) != n for k, n in FILES.items()):
        raise ValueError("Missing or repeated individual observations")
    return results


def generate(plan, stage, cache):
    units, prior = matrix(plan, stage)
    start = monotonic()
    info = manifest(plan, stage, prior)
    tables = {name: [] for name in FILES}
    for index, c in enumerate(units, 1):
        try:
            tasks = [replace(c, scenario=t, policy=r) for t, r in CELLS]
            raw = {k: fetch(plan, k, cache) for k in tasks}
            block = rows_for(c, raw, prior)
        except Exception as error:
            raise RuntimeError(f"The matched histories for {c.key} could not be verified") from error
        for name, entries in block.items():
            tables[name].extend(entries)
        if index == 1 or index % 20 == 0 or index == len(units):
            print(f"{plan}/{stage} {index}/{len(units)} | {index*10} histories | {monotonic()-start:.1f}s", flush=True)
    label = plan+"-"+stage
    files = {f"{label}-{k}.csv": table(v) for k, v in tables.items()}
    repeated, source = matrix(plan, stage)
    if units != repeated or manifest(plan, stage, source) != info:
        raise ValueError("Study or source table changed during verification")
    evidence = dict(**info, rows={k: len(v) for k, v in tables.items()},
                    outputs={k: sha(blob) for k, blob in files.items()})
    return {**files, label+".json": encode(evidence)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plans", nargs="+", choices=PLANS)
    parser.add_argument("--stage", choices=STAGES, default="controllers")
    parser.add_argument("--cache", type=Path, default=BUILD)
    parser.add_argument("--output", type=Path, default=DEST/"Measurements")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for plan in args.plans:
        files = generate(plan, args.stage, args.cache)
        if args.write:
            args.output.mkdir(exist_ok=True, parents=True)
        for name, data in files.items():
            if args.write:
                publish(args.output, name, data)
            if (args.output/name).read_bytes() != data:
                raise ValueError(f"{name} differs from published TA-13 evidence")


if __name__ == "__main__":
    main()
