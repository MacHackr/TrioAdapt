"""Paired TA-11 predictors. Do not combine 9300, 9301 and 9302 as independent trajectories."""
from __future__ import annotations

import argparse
from dataclasses import asdict, replace
import json
import os
from pathlib import Path
import subprocess
import sys
from time import monotonic

from analyze import RESULTS
from campaign import BUILD, ROOT, cases, write_atomic
from fork_runner import publish, table
from inference import grouped, load
from metrics import LENGTH, START, parse, score
from offset_check import ARMS, CLOCKS, GENERATED, READINGS, filter_checks, metadata, validate_tape
from prefix import HEADER, TZ, sha
from prefix_series import encode
from regime_feedback import OUTPUT as FEEDBACK
from regime_freeze import frozen
from regime_reference import inspect, recovery, SUBSETS
from regime_select import SWIFT, prerequisites, selected
from sensor_runner import pack, unpack

HERE = Path(__file__).parent
OUTPUT = RESULTS / "TA11"
CACHE = BUILD / "offset"
BINARY = BUILD / "regime-reference/trio-study"
GENERATOR = ROOT/"Research/Model/offset_design.py"
SUBGROUPS = ("offset", "offset-neutral")


def expected(arms=ARMS):
    return [c for group in SUBGROUPS for c in cases(group, arms)]


def inputs(digest, index):
    sources = [GENERATOR, GENERATED, FEEDBACK/"choice.json"]
    sources += [HERE/name for name in ("OFFSET.md", "offset_runner.py", "offset_check.py", "regime_reference.py",
                                      "regime_check.py", "regime_filter.py", "meal_decisions.py",
                                      "campaign.py", "metrics.py", "prefix.py")]
    sources += [SWIFT/name for name in ("OffsetTrial.swift", "OffsetEvaluation.swift", "Scenario.swift", "TransferTrial.swift",
               "Hovorka.swift", "Generated/RegimeChoice.swift", "Generated/RegimeSelection.swift",
               "Generated/RegimeWeights.swift", "Generated/MealSelection.swift", "Generated/ForecastSelection.swift")]
    return dict(binary_sha256=digest, response=index, tz=TZ, inputs={f.name: sha(f.read_bytes()) for f in sources},
                cases_sha256=sha(encode([asdict(c) for c in expected()])))


def command(binary, c):
    return [binary, "offset-evaluate", str(c.subject), str(c.seed), c.scenario, c.policy]


def fetch(binary, root, case, cache_only):
    path = root/(case.key + ".gz")
    if path.exists():
        return (*unpack(path.read_bytes()), True)
    if cache_only:
        raise FileNotFoundError(path)
    process = subprocess.run(command(binary, case), capture_output=True, env={**os.environ, "TZ": TZ}, timeout=1800)
    if process.returncode:
        raise RuntimeError(f"{case.key}: {process.returncode} " + process.stderr[-1000:].decode(errors="replace"))
    return process.stdout, process.stderr, False


def initial(raw, boundary):
    return sha(b"".join(raw.splitlines(keepends=True)[:boundary+1]))


def aligned(checks):
    common = {}
    warm = {}
    reviews = {}
    for case, r in checks.items():
        key = case.subject, case.scenario
        if common.setdefault(key, r["stimuli"]) != r["stimuli"]:
            raise ValueError(f"{case.key}: profile manipulation changed external disturbances")
        prefix = case.subject, case.seed, case.arm
        if warm.setdefault(prefix, r["initial"]) != r["initial"]:
            raise ValueError(f"{case.key}: divergence before onset")
        if reviews.setdefault((*prefix, case.scenario), r["review_prefix"]) != r["review_prefix"]:
            raise ValueError(f"{case.key}: artificial review influenced an earlier time")


def first_action(baseline, new):
    for i, (a, b) in enumerate(zip(baseline, new, strict=True)):
        if a["meal"] != b["meal"]:
            if a["meal"] <= b["meal"] or any(a[k] != b[k] for k in ("plasma", "cgm", "review", "reported", "scale")):
                raise ValueError(f"{i}: divergence before the first different meal response")
            return
        if a != b:
            raise ValueError(f"{i}: unexpected pre-action difference")


def audit(case, raw, evidence, index, model, choice):
    steady, levels = metadata(json.loads(evidence), case, index)
    parts = raw.split(HEADER)
    if parts[0] or len(parts) != len(ARMS)+1 or any(r.count(b"\n") != LENGTH for r in parts[1:]):
        raise ValueError("Incomplete trajectory or changed CSV layout")
    rows, proofs, observations, post = {}, {}, {}, {}
    prior = None
    for arm, part in zip(ARMS, parts[1:], strict=True):
        trial = replace(case, arm=arm)
        blob = HEADER + part
        row = score(trial, blob)
        trace = parse(blob)
        validate_tape(trial, trace)
        analogue = replace(trial, arm="regimeMemory") if arm == "regimeMemoryZero" else trial
        history, smaller = inspect(analogue, trace, levels)
        error, events = filter_checks(trial, trace, history, steady, model, choice, index)
        if arm in ("combined", "regime", "regimeZero"):
            prior = trace
        if arm in ("memory", "regimeMemory", "regimeMemoryZero"):
            first_action(prior, trace)
        rows[trial] = row
        proofs[trial] = dict(**asdict(trial), sha256=row["sha256"], stimuli=row["stimuli"],
                             initial=initial(blob, START), review_prefix=initial(blob, START+288),
                             steady=steady, starting=levels[10]["hourly"], reductions=smaller, error=error)
        observations[trial] = events
        if trial.scenario in SUBSETS:
            post[trial] = recovery(trial, trace)
    aligned(proofs)
    return rows, proofs, observations, post


def evaluate(binary, cache, require, probe):
    subprocess.run([sys.executable, GENERATOR], check=True)
    index, model, choice = frozen(), prerequisites(), selected()
    info = inputs(sha(binary.read_bytes()), index)
    local = cache/"predictors"
    local.mkdir(parents=True, exist_ok=True)
    if not (local/"identity.json").is_file() and any(local.iterdir()):
        raise ValueError("Missing or incompatible build receipt")
    publish(local, "identity.json", encode(info))
    start = monotonic()
    hits = 0
    full, tests, estimates, periods = {}, {}, {}, {}
    plan = expected(("adapt",))
    for i, c in enumerate(plan, 1):
        try:
            raw, proof, hit = fetch(binary, local, c, require)
            rows, checks, events, windows = audit(c, raw, proof, index, model, choice)
        except Exception as error:
            raise RuntimeError(c.key) from error
        if not hit:
            write_atomic(local/(c.key+".gz"), pack(raw, proof))
        hits += int(hit)
        full.update(rows)
        tests.update(checks)
        estimates.update(events)
        periods.update(windows)
        if i == 1 or i % 8 == 0 or i == len(plan):
            print(f"{i}/{len(plan)} | {len(full)} trajectories | {hits} cache | {monotonic()-start:.1f}s", flush=True)
        if probe:
            return {}
    if info != inputs(sha(binary.read_bytes()), index):
        raise ValueError("Method changed during observation")
    wanted = expected()
    if any(set(data) != set(wanted) for data in (full, tests, estimates)):
        raise ValueError("Missing intervention or history")
    aligned(tests)
    for group in SUBGROUPS:
        for arm in ARMS[1:]:
            grouped(group, full, arm, "adapt")
    pulse = [k for k in wanted if k.scenario in SUBSETS]
    records = [r for c in wanted for r in estimates[c]]
    count = len(CLOCKS)*3*4*(1+5*(len(READINGS)-1))
    if len(records) != count or set(periods) != set(pulse):
        raise ValueError("Missing estimate or post-pulse observation")
    tables = {"predictors.csv": table([full[k] for k in wanted]),
              "checks.csv": table([tests[k] for k in wanted]),
              "estimates.csv": table(records), "recovery.csv": table([periods[k] for k in pulse])}
    manifest = dict(**info, histories=len(plan), trajectories=len(full), estimates=count,
                    max_error=max(r["error"] for r in tests.values() if r["error"] is not None),
                    outputs={k: sha(data) for k, data in tables.items()})
    return {**tables, "predictors.json": encode(manifest)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, default=BINARY)
    parser.add_argument("--cache", type=Path, default=CACHE)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--cache-only", action="store_true")
    parser.add_argument("--probe", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.probe and args.write:
        parser.error("Incomplete measurements cannot be published")
    results = evaluate(args.binary, args.cache, args.cache_only, args.probe)
    for name, result in results.items():
        if args.write:
            args.output.mkdir(parents=True, exist_ok=True)
            publish(args.output, name, result)
        if result != (args.output/name).read_bytes():
            raise ValueError(f"{name}: earlier intervention results differ")
    if not args.probe:
        load(args.output/"predictors.csv", expected())
