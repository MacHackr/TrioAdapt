"""TA-21 paired simulations and immutable evidence. Only predeclared synthetic cases can be run."""
from __future__ import annotations

import argparse
import csv
from dataclasses import replace
import gzip
import io
from itertools import groupby, product
import json
import os
from pathlib import Path
import subprocess
from time import monotonic

from analyze import RESULTS, dataset
from campaign import BUILD, cases, write_atomic
from fork_runner import publish, table
from inference import HASH, load
from metrics import Case, LENGTH, SCENARIOS, parse, score
from pool_check import ARCHIVE, BASE, archive_rows, audit, checked, extract
from pool_math import require
from prefix import HEADER, TZ, sha
from schedule_cases import predictions, validate_pair
from sensor_runner import pack, unpack

HERE = Path(__file__).parent
OUTPUT = RESULTS / "TA21"
REVISION = "3342fc7388107bf405da5ae18ee592c8a9166b61"
PLANS = dict(pilot=20, freshS=160, freshH=320, primary=320, transfer=160)
ARMS = ("adapt", "pool", "equal")
SOURCES = ("POOLING.md", "POOLING_EVALUATION.md", "pool_math.py", "pool_check.py", "pool_runner.py",
           "prefix.py", "metrics.py", "inference.py", "fork_runner.py", "campaign.py",
           "schedule_cases.py", "sensor_runner.py")


def design(plan):
    if plan in ("pilot", "primary", "transfer"):
        tasks = [c for c in cases(plan, ["adapt"]) if plan != "pilot" or c.seed == 101]
    else:
        people = {"freshS": (1, 2), "freshH": (901, 902, 903, 904)}[plan]
        tasks = [Case("adapt", *x) for x in product(people, range(13101, 13109), SCENARIOS, ("fixed", "standard"))]
    require(len(set(tasks)) == len(tasks) == PLANS[plan])
    return tasks


def expanded(tasks, arms=ARMS):
    return [replace(case, arm=arm) for case in tasks for arm in arms]


def historical(plan):
    if plan in ("primary", "transfer"):
        return predictions(plan)
    if plan == "pilot":
        return dataset(plan, "ablation")
    return None


def encode(data):
    return (json.dumps(data, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()


def unique(items):
    result = dict(items)
    require(len(result) == len(items), "Repeated field in TA-21 evidence")
    return result


def compare_inputs(case, values, controls):
    ordered = [values[t] for t in expanded([case])]
    require(len({r["stimuli"] for r in ordered}) == 1, f"{case.key}: incomparable stimulus")
    if controls is not None:
        for field in ("sha256", "stimuli"):
            require(controls[case][field] == values[case][field], f"{case.key}: historical {field} changed")


def parse_trial(case, raw, evidence, controls):
    record = json.loads(evidence, object_pairs_hook=unique)
    require(isinstance(record, dict) and record.keys() == set(ARMS[1:]))
    blank, *streams = raw.split(HEADER)
    require(not blank and len(streams) == 3)
    values, reports, rows = {}, [], []
    for key, text in zip(expanded([case]), streams, strict=True):
        data = HEADER+text
        require(data.endswith(b"\n") and text.count(b"\n") == LENGTH)
        values[key] = score(key, data)
        if key.arm != "adapt":
            entries = record[key.arm]
            reports.append(audit(key, checked(parse(data), entries), full=True))
            rows.extend(archive_rows(key, entries))
    compare_inputs(case, values, controls)
    return list(values.values()), reports, rows


def signature(plan, digest, controls):
    require(HASH.fullmatch(digest))
    inputs = {path: sha((HERE/path).read_bytes()) for path in SOURCES}
    tasks = design(plan)
    match = sha(encode([controls[c]["sha256"] for c in tasks])) if controls is not None else None
    return dict(plan=plan, revision=REVISION, binary=digest, tz=TZ, inputs=inputs, historical=match,
                matrix=sha(encode([vars(c) for c in expanded(tasks)])), trials=len(tasks))


def prepare(args, controls):
    binary = args.program / "trio-pool"
    require((args.program/"revision").read_text().strip() == REVISION)
    spec = signature(args.plan, sha(binary.read_bytes()), controls)
    target = args.cache / args.plan
    target.mkdir(parents=True, exist_ok=True)
    name = "manifest.json"
    if not (target/name).exists():
        require(not any(target.iterdir()), "Unidentified TA-21 cache")
    publish(target, name, encode(spec))
    return binary, target, spec


def measure(binary, target, plan, task, controls, cache_only=False):
    path = target/(task.key+".gz")
    if path.exists():
        return (*parse_trial(task, *unpack(path.read_bytes()), controls), True)
    if cache_only:
        raise FileNotFoundError(path)
    command = [binary, plan, str(task.subject), str(task.seed), task.scenario, task.policy]
    result = subprocess.run(command, env={**os.environ, "TZ": TZ}, capture_output=True, timeout=300)
    if result.returncode:
        raise RuntimeError(f"{task.key}: {result.stderr[-600:].decode(errors='replace')}")
    measured = parse_trial(task, result.stdout, result.stderr, controls)
    write_atomic(path, pack(result.stdout, result.stderr))
    return (*measured, False)


def audit_cohort(values, tasks, controls):
    for task in tasks:
        compare_inputs(task, values, controls)
        if task.policy == "fixed":
            for key in expanded([task]):
                validate_pair(key, values)


def bundle(plan, outputs, spec, audits):
    return encode(dict(**spec, outputs={name: sha(data) for name, data in outputs.items()},
                       hours=sum(x["hours"] for x in audits), segments=sum(x["segments"] for x in audits)))


def execute(args):
    plan = args.plan
    tasks = design(plan)
    controls = historical(plan)
    binary, target, spec = prepare(args, controls)
    start = monotonic()
    measurements, reports, hours = [], [], []
    for i, task in enumerate(tasks, 1):
        try:
            records, audits, steps, cached = measure(binary, target, plan, task, controls, args.cache_only)
        except Exception as exc:
            raise RuntimeError(f"TA-21 {plan}: {task.key}") from exc
        measurements.extend(records)
        reports.extend(audits)
        hours.extend(steps)
        if i <= 2 or i % 10 == 0:
            print(f"{plan} {i}/{len(tasks)} {monotonic()-start:.1f}s {task.key} "
                  f"{'cache' if cached else 'computed'}", flush=True)
    require(sha(binary.read_bytes()) == spec["binary"])
    require(spec == signature(plan, spec["binary"], controls))
    scratch = target/"measurements.csv"
    write_atomic(scratch, table(measurements))
    values = load(scratch, expanded(tasks))
    audit_cohort(values, tasks, controls)
    outputs = {plan+"-measurements.csv": scratch.read_bytes(), plan+"-audit.csv": table(reports),
               plan+"-hours.csv.gz": gzip.compress(table(hours, ARCHIVE), compresslevel=5, mtime=0)}
    manifest = bundle(plan, outputs, spec, reports)
    if args.write:
        args.output.mkdir(parents=True, exist_ok=True)
        for name, data in outputs.items():
            publish(args.output, name, data)
        publish(args.output, plan+".json", manifest)
    else:
        require((args.output/(plan+".json")).read_bytes() == manifest)
        for name, data in outputs.items():
            require((args.output/name).read_bytes() == data)
    print(f"{plan} {len(values)} simulations, {len(hours)} verified hours, {sha(manifest)}", flush=True)


def recheck(data, tasks):
    rows = csv.DictReader(io.StringIO(gzip.decompress(data).decode()))
    require(tuple(rows.fieldnames) == ARCHIVE)
    groups = groupby(rows, lambda r: tuple(r[k] for k in BASE))
    outputs = []
    for case, (_, items) in zip(expanded(tasks, ARMS[1:]), groups, strict=True):
        outputs.append(audit(case, extract(case, items), full=False))
    return outputs


def verify(plan, folder=OUTPUT):
    """Repeat the audit using the published issued inputs and the frozen comparison cohort."""
    manifest = (folder/(plan+".json")).read_bytes()
    receipt = json.loads(manifest, object_pairs_hook=unique)
    controls, tasks = historical(plan), design(plan)
    spec = signature(plan, receipt["binary"], controls)
    names = [plan+suffix for suffix in ("-measurements.csv", "-audit.csv", "-hours.csv.gz")]
    outputs = {name: (folder/name).read_bytes() for name in names}
    values = load(folder/names[0], expanded(tasks))
    audit_cohort(values, tasks, controls)
    reports = recheck(outputs[names[2]], tasks)
    require(table(reports) == outputs[names[1]], "Stored score or path audit differs from recomputation")
    require(manifest == bundle(plan, outputs, spec, reports), "Changed TA-21 receipt or input")
    print(f"{plan}: {len(values)} verified simulations, {receipt['hours']} recalculated hours, {sha(manifest)}")
    return values, reports


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=PLANS)
    parser.add_argument("--program", type=Path, default=BUILD/"pool-release")
    parser.add_argument("--cache", type=Path, default=BUILD/"pooling")
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--cache-only", action="store_true")
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--write", action="store_true")
    group.add_argument("--verify", action="store_true", help="Audit the published files without the raw Swift runs")
    args = parser.parse_args()
    if args.verify:
        verify(args.plan, args.output)
    else:
        execute(args)
