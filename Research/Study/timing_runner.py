"""TA-09b, run two timing interventions for each fixed source. Reconstruct the frozen daily file exactly."""
from __future__ import annotations

import argparse
from dataclasses import asdict
import json
import os
from pathlib import Path
import shutil
import subprocess
from time import monotonic

from analyze import RESULTS, dataset
from campaign import PRODUCT, write_atomic
from fork_runner import publish, table
from notice import digest, encode
from notice_audit import PLANS
from notice_capture import SWIFT, TZ
from notice_runner import sources
from review_bound import OUTPUT, SOURCE, model, identity, swift, verify
from sensor_runner import pack, unpack
from timing_audit import audit, POLICIES

HERE = Path(__file__).parent
ANCHOR = "bb7060ef84307f66db848823922116ceb64675f7809ff9cfc20e704ba883978c"
PILOTS = {"primary": (3, 4101, "stable"), "transfer": (107, 8101, "down"),
          "coordination": (308, 9201, "down"), "validation": (208, 9101, "pulseDown")}


def manifest(plan, key):
    if plan not in PLANS:
        raise ValueError("Unexpected group")
    _, limits = model()
    if swift(limits) != SOURCE.read_bytes():
        raise ValueError("Changed early planning rule")
    files = [HERE/name for name in ("notice_runner.py", "notice_model.py", "notice_audit.py", "notice.py",
                                    "timing_audit.py", "timing_runner.py", "metrics.py", "cadence.py", "prefix.py")]
    files += [SOURCE, OUTPUT/"bound.json", SWIFT/"Control/ReviewTiming.swift", SWIFT/"TimingTrial.swift",
              SWIFT/"Control/NoticePlan.swift", RESULTS/"TA07"/f"{plan}-combined-constant-current-memory.csv"]
    return dict(plan=plan, tz=TZ, binary_sha256=key, policies=list(POLICIES),
                design_sha256=digest(encode([asdict(c) for c in sources(plan)])),
                inputs={**identity(), **{p.name: digest(p.read_bytes()) for p in files}})


def measure(models, binary, folder, case, daily, only):
    path = folder / (case.key + ".gz")
    hit = path.exists()
    if hit:
        payload, info = unpack(path.read_bytes())
    elif not only:
        result = subprocess.run([binary, "timing-trial", case.arm, str(case.subject), str(case.seed), case.scenario],
                                env={**os.environ, "TZ": TZ}, capture_output=True, timeout=600)
        if result.returncode:
            raise ValueError(f"{case.key}: study execution failed {result.stderr[-500:]!r}")
        payload, info = result.stdout, result.stderr
    else:
        raise FileNotFoundError(path)
    rows, logs = audit(models, case, payload, info, daily)
    if not hit:
        write_atomic(path, pack(payload, info))
    return rows, logs, hit


def execute(args, plan, models):
    binary, cache = args.cache/"trio-study", args.cache/plan
    cache.mkdir(parents=True, exist_ok=True)
    if not binary.exists():
        shutil.copy2(args.binary, binary)
    if binary.read_bytes() != args.binary.read_bytes():
        raise ValueError("The study executable must match the initial cache")
    paper = manifest(plan, digest(binary.read_bytes()))
    name = plan+".json"
    if not (args.cache/name).exists() and any(cache.iterdir()):
        raise ValueError("Missing design for existing cases")
    if args.output.resolve() == OUTPUT.resolve() and ANCHOR != paper["binary_sha256"]:
        raise ValueError("Choose a separate output folder for a rebuild")
    publish(args.cache, name, encode(paper))
    planned = sources(plan)
    daily = dataset(plan, "combined", left="memory")
    if args.pilot:
        planned = [c for c in planned if (c.subject, c.seed, c.scenario) == PILOTS[plan]]
        if len(planned) != 2:
            raise ValueError("Both controllers required")
    print(plan, len(planned), "x", len(POLICIES), paper["binary_sha256"], flush=True)
    start, answers, journal, hits = monotonic(), [], [], 0
    for i, case in enumerate(planned, 1):
        try:
            rows, logs, hit = measure(models, binary, cache, case, daily[case], args.cache_only)
        except Exception as error:
            raise RuntimeError(f"TA-09b: {case.key}") from error
        hits += int(hit)
        answers.extend(rows)
        journal.extend(logs)
        if i == 1 or i % 20 == 0 or i == len(planned):
            print(plan, f"{i}/{len(planned)} {monotonic()-start:.1f}s {len(answers)} runs {hits} cache entries", flush=True)
    if args.pilot:
        return
    if manifest(plan, digest(binary.read_bytes())) != paper:
        raise ValueError("Inputs changed during collection")
    if len(answers) != len(planned)*2 or len(journal) != len(answers)*5:
        raise ValueError("Incomplete TA-09b histories")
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
    verify()
    ranks, _ = model()
    for cohort in parameters.plans:
        execute(parameters, cohort, ranks)
