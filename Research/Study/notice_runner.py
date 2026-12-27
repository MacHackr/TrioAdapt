"""Replay both frozen TA-09 controllers under five invitation schedules with separate feedback."""
from __future__ import annotations

import argparse
from dataclasses import asdict, replace
import json
import os
from pathlib import Path
import shutil
import subprocess
from time import monotonic

from analyze import RESULTS, dataset
from campaign import CADENCE, PRODUCT, cases, write_atomic
from fork_runner import publish, table
from notice import CONTROLLERS, DIRECTIONS, digest, encode
from notice_audit import PLANS, POLICIES, audit
from notice_capture import SWIFT, TZ
from notice_lock import receipt
from notice_model import bound
from sensor_runner import pack, unpack

HERE = Path(__file__).parent
OUTPUT = RESULTS / "TA09"
TRAINING = OUTPUT / "Training"
ANCHOR = "d780d606bf78646744158a49a37b268a17fab144636c972604d40a519ac7accc"


def frozen():
    rank = json.loads((TRAINING/"ranking.json").read_bytes())
    audited = json.loads((TRAINING/"parity.json").read_bytes())
    if (audited != receipt() or audited["examples"] != 25200 or audited["rankings"] != 50400 or audited["features"] != 1108800
            or audited["model"] != digest((TRAINING/"ranking.json").read_bytes())
            or rank["source_sha256"] != digest((SWIFT/"Generated/NoticeRanks.swift").read_bytes())
            or rank["groups_sha256"] != digest((TRAINING/"groups.csv").read_bytes())
            or set(rank["models"]) != set(DIRECTIONS)):
        raise ValueError("A verified, unchanged TA-09 integer ranking is required")
    for item in rank["models"].values():
        bound(item)
    return rank["models"]


def sources(plan):
    if plan not in PLANS:
        raise ValueError("Unexpected follow-up plan")
    return [case for case in cases(plan, CONTROLLERS) if case.policy == "standard"]


def controls(plan):
    daily = dataset(plan, "combined", left="memory")
    sparse = {}
    if plan in CADENCE.values():
        calendar = next(key for key, name in CADENCE.items() if name == plan)
        values = dataset(calendar, "combined")
        sparse = {replace(case, policy="standard"): info for case, info in values.items() if case.arm == "combined"}
    return daily, sparse


def manifest(plan, key):
    files = [HERE/name for name in ("NOTICE.md", "notice_runner.py", "notice_audit.py", "notice.py", "notice_model.py",
                                    "inference.py", "cadence.py", "metrics.py", "prefix.py")]
    files += [SWIFT/"Generated"/name for name in ("MealTrees.swift", "ForecastSelection.swift",
                                                  "MealSelection.swift", "NoticeRanks.swift")]
    files += [TRAINING/name for name in ("capture.json", "ranking.json", "parity.json")]
    files += [RESULTS/"TA07"/f"{plan}-combined-constant-current-memory.csv"]
    if plan in CADENCE.values():
        calendar = next(key for key, name in CADENCE.items() if name == plan)
        files += [RESULTS/"TA05"/f"{calendar}-combined.csv"]
    return dict(plan=plan, tz=TZ, binary_sha256=key, policies=list(POLICIES),
                design_sha256=digest(encode([asdict(c) for c in sources(plan)])),
                inputs={p.name: digest(p.read_bytes()) for p in files})


def prepare(cache, source, plan):
    executable, folder = cache/"trio-study", cache/plan
    folder.mkdir(parents=True, exist_ok=True)
    if not executable.exists():
        shutil.copy2(source, executable)
    if executable.read_bytes() != source.read_bytes():
        raise ValueError("Binary different from saved trial")
    design = manifest(plan, digest(executable.read_bytes()))
    name = plan+".json"
    if not (cache/name).exists() and any(folder.iterdir()):
        raise ValueError("Existing cache with no design")
    publish(cache, name, encode(design))
    return executable, folder, design


def measure(models, binary, folder, case, daily, sparse, only):
    path = folder / (case.key + ".gz")
    hit = path.exists()
    if hit:
        payload, info = unpack(path.read_bytes())
    elif not only:
        result = subprocess.run([binary, "notice-trial", case.arm, str(case.subject), str(case.seed), case.scenario],
                                env={**os.environ, "TZ": TZ}, capture_output=True, timeout=600)
        if result.returncode:
            raise ValueError(f"{case.key}: study execution failed {result.stderr[-500:]!r}")
        payload, info = result.stdout, result.stderr
    else:
        raise FileNotFoundError(path)
    rows, logs = audit(models, case, payload, info, daily, sparse)
    if not hit:
        write_atomic(path, pack(payload, info))
    return rows, logs, hit


def execute(args, plan, models):
    binary, cache, paper = prepare(args.cache, args.binary, plan)
    if args.output.resolve() == OUTPUT.resolve() and ANCHOR != paper["binary_sha256"]:
        raise ValueError("Use the designated binary for the original archive, or choose a separate output folder")
    planned = sources(plan)
    daily, sparse = controls(plan)
    if args.pilot:
        planned = [c for c in planned if (c.subject, c.seed, c.scenario) in (
            (3, 4101, "stable"), (107, 8101, "down"), (208, 9101, "pulseDown"), (308, 9201, "down"))]
        if len(planned) != 2:
            raise ValueError("Both controllers required")
    print(plan, len(planned), "x", len(POLICIES), paper["binary_sha256"], flush=True)
    start, answers, journal, hits = monotonic(), [], [], 0
    for i, case in enumerate(planned, 1):
        try:
            rows, logs, hit = measure(models, binary, cache, case, daily[case], sparse.get(case), args.cache_only)
        except Exception as error:
            raise RuntimeError(f"TA-09: {case.key}") from error
        hits += int(hit)
        answers.extend(rows)
        journal.extend(logs)
        if i == 1 or i % 20 == 0 or i == len(planned):
            print(plan, f"{i}/{len(planned)} {monotonic()-start:.1f}s {len(answers)} runs {hits} cache entries", flush=True)
    if args.pilot:
        return
    if manifest(plan, digest(binary.read_bytes())) != paper:
        raise ValueError("Inputs changed during collection")
    if len(answers) != len(planned)*5 or len(journal) != len(answers)*5:
        raise ValueError("Incomplete TA-09 histories")
    data, events = table(answers), table(journal)
    result = dict(**paper, runs=len(answers), trials_sha256=digest(data), events_sha256=digest(events))
    args.output.mkdir(parents=True, exist_ok=True)
    publish(args.output, f"{plan}-trials.csv", data)
    publish(args.output, f"{plan}-events.csv", events)
    publish(args.output, f"{plan}-manifest.json", (json.dumps(result, indent=2, sort_keys=True)+"\n").encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, default=PRODUCT)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--plans", nargs="+", choices=PLANS, default=PLANS)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--cache-only", action="store_true")
    parameters = parser.parse_args()
    models = frozen()
    for cohort in parameters.plans:
        execute(parameters, cohort, models)
