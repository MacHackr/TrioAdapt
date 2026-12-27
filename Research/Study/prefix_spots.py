"""Independent post-approval spot checks for TA-02 and TA-07 without changing either campaign."""
from __future__ import annotations

import argparse
from dataclasses import asdict
import gzip
import json
from pathlib import Path
from time import monotonic

from analyze import RESULTS
from campaign import BUILD, cases, run_one
from checkpoint import BINARIES
from fork_runner import publish
from inference import load
from metrics import Case, score
from prefix import TZ, sha
from prefix_controls import BASE_BINARY, signature
from prefix_series import PLANS, encode

SINGLE = {"primary": "dynamic", "coordination": "coordination"}
BATCH = {"primary": "sigmoid", "coordination": "coordination-reference"}
COORDINATION = "04b8a4a3d30182c15784c37188ec9251ba8a0ccb988f45f1261abe2a9f4e64b0"
PROGRAMS = {"primary": (BINARIES["TA02"], BASE_BINARY), "coordination": (COORDINATION, COORDINATION)}
CHECKS = {"primary": (Case("sigmoid", 8, 4103, "up", "fixed"), Case("sigmoid", 10, 4104, "down", "standard")),
          "coordination": (Case("trio", 306, 9201, "pulseDown", "fixed"), Case("trio", 308, 9201, "up", "standard"))}


def design(plan, base):
    arm, code = PLANS[plan]
    prior = base/code/"prefix-controls.json"
    approved = json.loads(prior.read_bytes())
    direct, shared = PROGRAMS[plan]
    if (approved["binary_sha256"] != shared or len(approved["controls"]) != 3
            or sum(len(c["traces"]) for c in approved["controls"]) != 30):
        raise ValueError("Missing or incompatible original approval")
    selected = CHECKS[plan]
    if (not set(selected) <= set(cases(plan, [arm])) or len(set(selected)) != 2 or
            any((c.arm, c.subject, c.seed) == (r["arm"], r["subject"], r["seed"])
                for c in selected for r in approved["controls"])):
        raise ValueError("Unexpected or repeated control cell")
    return dict(plan=plan, tz=TZ, direct_sha256=direct, shared_sha256=shared, controls_sha256=signature(prior),
                source_sha256=signature(Path(__file__)), checks=[asdict(c) for c in selected])


def compare(case, direct, shared):
    if direct != shared:
        raise ValueError(f"{case.key}: single-run and shared histories differ")
    return dict(key=case.key, sha256=sha(direct), bytes_compared=len(direct))


def calculate(plan, root, spec, build=False):
    first = monotonic()
    binary, work = root/SINGLE[plan]/"trio-study", root/BATCH[plan]
    cache = root/"followup"/plan
    if (signature(binary), signature(work/"trio-study")) != PROGRAMS[plan]:
        raise ValueError("Historical program mismatch")
    if not any((work/"histories").glob("*.audit.json")):
        raise ValueError("Original series must have begun")
    if build:
        if not (cache/"identity.json").is_file() and cache.is_dir() and any(cache.iterdir()):
            raise ValueError("Unexpected cache contents")
        cache.mkdir(parents=True, exist_ok=True)
        publish(cache, "identity.json", encode(spec))
    if (cache/"identity.json").read_bytes() != encode(spec):
        raise ValueError("Previously archived inputs changed")
    observations = []
    for c in CHECKS[plan]:
        filename = c.key+".csv.gz"
        if build:
            _, hit = run_one(binary, cache, c)
            print(c.key, "cache" if hit else "computed", f"{monotonic()-first:.1f}s", flush=True)
        data = gzip.decompress((cache/filename).read_bytes())
        score(c, data)
        path = work/"traces"/filename
        if not build or path.is_file():
            marker = work/"histories"/f"{c.arm}-{c.subject}-{c.seed}.audit.json"
            if not marker.is_file():
                raise ValueError("Incomplete measured batch")
            observations.append(compare(c, data, gzip.decompress(path.read_bytes())))
    if (signature(binary), signature(work/"trio-study")) != PROGRAMS[plan]:
        raise ValueError("Program changed during spot checks")
    return observations


def confirm(plan, root, spec, rows):
    arm, code = PLANS[plan]
    path = root/code/f"{plan}-{arm}.csv"
    data = load(path, cases(plan, [arm]))
    for c, result in zip(CHECKS[plan], rows, strict=True):
        if (result["key"] != c.key or result["sha256"] != data[c]["sha256"]
                or type(result["bytes_compared"]) is not int or result["bytes_compared"] <= 2304):
            raise ValueError("Incomplete or changed post-approval controls")
    return encode(dict(**spec, series_sha256=signature(path), verified=rows))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=PLANS)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--build", action="store_true", help="Compute the two isolated direct runs after approval")
    group.add_argument("--write", action="store_true", help="Compare and publish after finalizing the main series")
    args = parser.parse_args()
    info = design(args.plan, RESULTS)
    output = RESULTS/PLANS[args.plan][1]/"prefix-spots.json"
    if args.build:
        calculate(args.plan, BUILD, info, True)
    else:
        entries = (calculate(args.plan, BUILD, info) if args.write
                   else json.loads(output.read_bytes())["verified"])
        body = confirm(args.plan, RESULTS, info, entries)
        if args.write:
            publish(output.parent, output.name, body)
        if output.read_bytes() != body:
            raise ValueError("Unexpected confirmation archive")
        print(args.plan, "verified", sum(r["bytes_compared"] for r in entries), "bytes")
