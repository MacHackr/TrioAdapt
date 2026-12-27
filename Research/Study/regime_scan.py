"""Resumable TA-10b selection. Each atomic cache entry includes all 148 runs of a history."""
from __future__ import annotations

import argparse
import gzip
import json
import os
from pathlib import Path
import subprocess
from time import monotonic

from campaign import BUILD, write_atomic
from fork_runner import publish, table
from prefix import TZ, sha
from prefix_series import encode
from regime_feedback import OUTPUT, ARMS, CELLS, histories, ranking, validate
from regime_select import OUTPUT as TRACKING, SWIFT, selected, prerequisites

HERE = Path(__file__).parent
BINARY = BUILD / "regime-feedback/trio-study"
WORK = BUILD / "regime-feedback/campaign"
PILOT = [(1, 9993), (904, 9995)]


def inputs(binary):
    sources = [HERE/name for name in ("REGIME_FEEDBACK.md", "regime_audit.py", "regime_feedback.py", "regime_scan.py")]
    sources += [SWIFT/name for name in ("RegimeDevelopment.swift", "RegimeFeedback.swift",
                "Control/RegimeController.swift", "Control/RegimeLoop.swift", "Control/PredictiveController.swift",
                "Control/RegimeWindow.swift", "Control/RegimePosterior.swift", "Generated/RegimeSelection.swift",
                "Generated/RegimeWeights.swift")]
    sources += [TRACKING/"parameters.json", TRACKING/"calibration-parity.json"]
    return dict(binary_sha256=sha(binary.read_bytes()), inputs={f.name: sha(f.read_bytes()) for f in sources})


def prepare(binary, cache, group):
    prerequisites()
    p = selected()
    plan = PILOT if group == "pilot" else histories(group)
    info = dict(**inputs(binary), selected=p.index, group=group, histories=len(plan),
                design_sha256=sha(encode(plan)), tz=TZ)
    folder = cache/group
    folder.mkdir(parents=True, exist_ok=True)
    if not (folder/"identity.json").is_file() and any(folder.iterdir()):
        raise ValueError("Cache lacks a build receipt")
    publish(folder, "identity.json", encode(info))
    return plan, folder, info


def execute(binary, subject, seed, variant=None):
    cmd = ["regime-feedback" if variant is None else "regime-audit", str(subject), str(seed)]
    if variant:
        cmd.extend(map(str, variant))
    trial = subprocess.run([binary, *cmd], capture_output=True, env={**os.environ, "TZ": TZ}, timeout=1800)
    if trial.returncode:
        raise RuntimeError(f"{cmd}: {trial.returncode} " + trial.stderr[-1200:].decode(errors="replace"))
    if variant is None:
        if trial.stderr:
            raise ValueError("Unexpected output during scan")
        return trial.stdout
    return trial.stdout, trial.stderr


def scan(binary, folder, subject, seed, cache_only=False):
    path = folder / f"{subject}-{seed}.json.gz"
    hit = path.exists()
    if hit:
        payload = gzip.decompress(path.read_bytes())
    else:
        if cache_only:
            raise FileNotFoundError(path)
        payload = execute(binary, subject, seed)
    rows = validate(subject, seed, json.loads(payload))
    if not hit:
        write_atomic(path, gzip.compress(payload, compresslevel=5, mtime=0))
    return rows, sha(payload), hit


def evaluate(group, binary, root, cache_only):
    cases, folder, record = prepare(binary, root, group)
    start = monotonic()
    evidence = []
    summaries = []
    hits = 0
    for i, (subject, seed) in enumerate(cases, 1):
        try:
            rows, signature, hit = scan(binary, folder, subject, seed, cache_only)
        except Exception as error:
            raise RuntimeError(f"{group} at {subject}/{seed}") from error
        evidence.append(dict(subject=subject, seed=seed, sha256=signature))
        summaries.extend(rows)
        hits += int(hit)
        if i == 1 or i % 8 == 0 or i == len(cases):
            print(f"{group} {i}/{len(cases)} | {len(summaries)} trials | {hits} cache | {monotonic()-start:.1f}s", flush=True)
    if (cases, folder, record) != prepare(binary, root, group) or len(summaries) != len(cases)*len(ARMS)*len(CELLS):
        raise ValueError("Incomplete intervention matrix or changed inputs")
    if group == "pilot":
        print("Pilot only. No ranking or publication.")
        return {}
    order, paired = ranking(summaries)
    print("Preliminary choice", order[0], flush=True)
    tables = {"search.csv": table(summaries), "paired.csv": table(paired),
              "ranking.csv": table(order), "sources.csv": table(evidence)}
    record.update(trials=len(summaries), within_bounds=sum(r["P_exact"] == "0" for r in order),
                  provisional=order[0]["index"], outputs={key: sha(data) for key, data in tables.items()})
    return {**tables, "search.json": encode(record)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=("pilot", "search"))
    parser.add_argument("--binary", type=Path, default=BINARY)
    parser.add_argument("--cache", type=Path, default=WORK)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--cache-only", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.group == "pilot" and (args.write or args.cache_only):
        parser.error("Use pilot only as a technical exercise")
    documents = evaluate(args.group, args.binary, args.cache, args.cache_only)
    for name, result in documents.items():
        if args.write:
            args.output.mkdir(parents=True, exist_ok=True)
            publish(args.output, name, result)
        if (args.output/name).read_bytes() != result:
            raise ValueError(f"{name}: earlier intervention results differ")


if __name__ == "__main__":
    main()
