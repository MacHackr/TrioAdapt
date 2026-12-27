"""TA-12b exact schedule enumeration. Only synthetic case identifiers are sent to Swift."""
from __future__ import annotations

import argparse
from dataclasses import asdict, replace
import json
import os
from pathlib import Path
import subprocess
from time import monotonic

from campaign import BUILD, write_atomic
from fork_runner import publish, table
from inference import HASH
from prefix import TZ, sha
from prefix_controls import signature
from prefix_series import encode
from regime_freeze import frozen
from regime_reference import BINARY
from regime_select import SWIFT
from schedule_cases import HERE, OUTPUT, PLANS, arms, direct_cases, fixed, predictions
from schedule_check import compare_direct, endpoints, inspect
from sensor_runner import pack, unpack

DEST = OUTPUT/"Schedules"
WORK = BUILD/"schedule-review"


def identity(binary_digest, index):
    names = ("NECESSITY.md", "necessity.py", "schedule_cases.py", "schedule_check.py", "schedule_runner.py",
             "cadence.py", "regime_check.py", "metrics.py", "inference.py", "campaign.py")
    sources = [HERE/name for name in names]
    sources += [SWIFT/name for name in ("ScheduleSearch.swift", "ScheduleStudy.swift", "Trial.swift",
               "StudyExport.swift", "Scenario.swift", "RegimeEvaluation.swift", "OffsetTrial.swift",
               "Generated/OffsetProfiles.swift", "Generated/RegimeChoice.swift", "Generated/RegimeSelection.swift",
               "Generated/MealSelection.swift", "Generated/ForecastSelection.swift")]
    return dict(binary_sha256=binary_digest, tz=TZ, response=index, inputs={p.name: signature(p) for p in sources})


def command(binary, c, direct):
    mode = "direct" if direct else "classes"
    return [binary, "schedule-search", str(c.subject), str(c.seed), c.scenario, c.arm, mode]


def fetch(binary, folder, case, response, direct, cache_only):
    path = folder / (case.key + (".direct.gz" if direct else ".classes.gz"))
    hit = path.is_file()
    if hit:
        blob, proof = unpack(path.read_bytes())
    else:
        if cache_only:
            raise FileNotFoundError(path)
        outcome = subprocess.run(command(binary, case, direct), capture_output=True,
                                 env={**os.environ, "TZ": TZ}, timeout=1800)
        if outcome.returncode:
            raise RuntimeError(f"{case.key}: {outcome.returncode}, {outcome.stderr[-1000:]!r}")
        blob, proof = outcome.stdout, outcome.stderr
    records = inspect(case, blob, proof, response, direct)
    if not hit:
        write_atomic(path, pack(blob, proof))
    return records, sha(proof), hit


def controls(binary, cache, info, cache_only, probe):
    rows = []
    start = monotonic()
    for i, (plan, c) in enumerate(direct_cases(), 1):
        packed, digest, hit = fetch(binary, cache, c, info["response"], False, cache_only)
        direct, proof, other = fetch(binary, cache, c, info["response"], True, cache_only)
        size = compare_direct(packed, direct)
        rows.append(dict(plan=plan, case=asdict(c), classes=len(packed), direct=len(direct), exact_bytes=size,
                         sources=[sha(x.raw) for x in direct], classes_sha256=digest, direct_sha256=proof))
        print(f"{i}/12 | {monotonic()-start:.1f}s | {c.key} | {len(packed)} classes",
              "cache" if hit and other else "computed", flush=True)
        if probe:
            return {}
    evidence = dict(**info, controls=rows, histories=sum(r["direct"] for r in rows),
                    exact_bytes=sum(r["exact_bytes"] for r in rows))
    return {"controls.json": encode(evidence)}


def approved(folder, info):
    path = folder/"controls.json"
    receipt = json.loads(path.read_bytes())
    if receipt["histories"] != 384 or receipt["exact_bytes"] != sum(r["exact_bytes"] for r in receipt["controls"]):
        raise ValueError("Incomplete independent controls")
    for (plan, c), r in zip(direct_cases(), receipt["controls"], strict=True):
        if (r["plan"] != plan or r["case"] != asdict(c) or r["direct"] != 32
                or len(r["sources"]) != 32 or not 1 <= r["classes"] <= 13 or r["exact_bytes"] <= 0
                or any(not HASH.fullmatch(k) for k in (r["classes_sha256"], r["direct_sha256"], *r["sources"]))):
            raise ValueError("Wrong direct controls")
    if any(receipt.get(k) != v for k, v in info.items()):
        raise ValueError("Control sources, response or executable differ")
    return signature(path)


def input_table(plan, prior, controls_digest):
    wanted = fixed(plan, arms(plan))
    return dict(plan=plan, jobs=len(wanted), schedules=32*len(wanted), controls_sha256=controls_digest,
                cases_sha256=sha(encode([asdict(c) for c in wanted])),
                prior_sha256=sha(encode({c.key: v["sha256"] for c, v in prior.items()})))


def execute(plan, binary, cache, folder, info, cache_only, probe):
    checks = approved(folder, info)
    prior = predictions(plan)
    spec = input_table(plan, prior, checks)
    publish(cache, f"{plan}.json", encode(spec))
    tasks = fixed(plan, arms(plan))
    entries, links = [], []
    hits = 0
    start = monotonic()
    for i, c in enumerate(tasks, 1):
        try:
            records, digest, hit = fetch(binary, cache, c, info["response"], False, cache_only)
            stamps = endpoints(c, records, prior)
        except Exception as error:
            raise RuntimeError(c.key) from error
        ref = prior[replace(c, arm="combined")]["stimuli"]
        if any(r.stimulus != ref for r in records):
            raise ValueError(f"{c.key}: different exposure from earlier controller")
        hits += int(hit)
        entries.extend(r.record(c) for r in records)
        links.append(dict(arm=c.arm, subject=c.subject, seed=c.seed, scenario=c.scenario, classes=len(records),
                          evidence_sha256=digest, fixed=stamps["fixed"], standard=stamps["standard"],
                          spaced=stamps.get("spaced", "")))
        if i == 1 or i % 20 == 0 or i == len(tasks):
            print(f"{plan} {i}/{len(tasks)} | {len(entries)} classes | {hits} cache | {monotonic()-start:.1f}s",
                  flush=True)
        if probe:
            return {}
    if spec != input_table(plan, predictions(plan), approved(folder, info)):
        raise ValueError("Prior results or verified controls changed")
    if sum(r["plans"] for r in entries) != spec["schedules"]:
        raise ValueError("Incomplete total schedule coverage")
    tables = {plan+".csv": table(entries), plan+"-links.csv": table(links)}
    record = dict(**info, **spec, classes=len(entries), comparisons=sum(2+bool(r["spaced"]) for r in links),
                  outputs={k: sha(v) for k, v in tables.items()})
    return {**tables, plan+".json": encode(record)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plans", nargs="+", choices=("controls", *PLANS))
    parser.add_argument("--binary", type=Path, default=BINARY)
    parser.add_argument("--cache", type=Path, default=WORK)
    parser.add_argument("--output", type=Path, default=DEST)
    parser.add_argument("--cache-only", action="store_true")
    parser.add_argument("--probe", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.probe and args.write:
        parser.error("Probes cannot be published")
    response = frozen()
    info = identity(signature(args.binary), response)
    args.cache.mkdir(parents=True, exist_ok=True)
    if not (args.cache/"identity.json").is_file() and any(args.cache.iterdir()):
        raise ValueError("Previous raw data without a schedule receipt")
    publish(args.cache, "identity.json", encode(info))
    for plan in args.plans:
        if plan == "controls":
            outputs = controls(args.binary, args.cache, info, args.cache_only, args.probe)
        else:
            outputs = execute(plan, args.binary, args.cache, args.output, info, args.cache_only, args.probe)
        if info != identity(signature(args.binary), response):
            raise ValueError("Changed inputs or program")
        for name, blob in outputs.items():
            if args.write:
                args.output.mkdir(parents=True, exist_ok=True)
                publish(args.output, name, blob)
            if (args.output/name).read_bytes() != blob:
                raise ValueError(f"{name}: differences from archived schedules")


if __name__ == "__main__":
    main()
