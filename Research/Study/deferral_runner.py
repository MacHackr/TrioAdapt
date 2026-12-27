"""TA-14 synthetic feedback job runner. Reserved test and repeated histories require the committed choice."""
from __future__ import annotations

import argparse
from dataclasses import asdict
import json
import os
from pathlib import Path
import subprocess
from time import monotonic

from campaign import BUILD, ROOT, write_atomic
from deferral import PLANS, RANGES, STAGES, tasks
from deferral_check import COLUMNS, inspect
from fork_runner import publish, table
from inference import HASH
from prefix import TZ, sha
from prefix_controls import signature
from prefix_series import encode
from regime_freeze import frozen
from regime_select import SWIFT
from schedule_analysis import DEST as SCHEDULES, archive
from schedule_cases import HERE, RESULTS, predictions
from sensor_runner import pack, unpack

DEST = RESULTS / "TA14"
FOLDER = DEST / "Measurements"
WORK = BUILD / "deferral-study"
COLLECT = BUILD / "deferral-setup/trio-study"
SELECTED = BUILD / "deferral-selected/trio-study"
SOURCE = SWIFT / "Generated/DeferralChoice.swift"
UNSET = b"""// TA-14. No fitted model is available to the first data-collection binary.
// Reserved tests and repeats remain locked until the documented choice is committed.
extension TrioAdapt.DeferralScore {
    static var selected: Self? { nil }
}
"""
INDEX = ("subject", "seed", "scenario", "runs", "profiles_sha256", "raw_sha256", "manifest_sha256")


def identity(group, binary_digest, selected=False):
    if not HASH.fullmatch(binary_digest) or selected != (group == "test" or group in PLANS):
        raise ValueError(f"{group}: invalid identity")
    requested = tasks(group)
    names = ("DEFERRAL.md", "deferral.py", "deferral_check.py", "deferral_runner.py", "cadence.py",
             "metrics.py", "review_bound.py", "notice.py", "regime_check.py", "offset_check.py", "schedule_check.py")
    # Bind this study's complete Swift entry point and the actual executable.
    # The package dispatcher may register other, independent experiments later.
    sources = [HERE/name for name in names]
    sources += [SWIFT/name for name in ("DeferralExport.swift", "DeferralStudy.swift",
                "Control/DeferralRule.swift", "Control/DeferralLoop.swift", "Control/ReviewTiming.swift",
                "ForecastTraining.swift", "TransferTrial.swift", "Trial.swift", "Scenario.swift",
                "RegimeEvaluation.swift", "OffsetTrial.swift", "StudyExport.swift", "Generated/OffsetProfiles.swift",
                "Generated/Selection.swift", "Generated/ForecastSelection.swift", "Generated/MealSelection.swift",
                "Generated/MealTrees.swift")]
    marker = b"        private static func export("
    exports = [(SWIFT/name).read_bytes().split(marker) for name in ("StudyExport.swift", "DeferralExport.swift")]
    if not all(len(pair) == 2 for pair in exports) or exports[0][1] != exports[1][1]:
        raise ValueError("CSV export differs from the original study")
    inputs = {str(p.relative_to(ROOT)): signature(p) for p in sources}
    inputs[str(SOURCE.relative_to(ROOT))] = signature(SOURCE) if selected else sha(UNSET)
    if selected:
        inputs["choice"] = signature(DEST/"Selection/choice.json")
    if group in PLANS:
        inputs["schedule"] = signature(SCHEDULES/(group+".json"))
        inputs["direct"] = signature(SCHEDULES/"branches.json")
    return dict(group=group, binary_sha256=binary_digest, tz=TZ, inputs=inputs, tasks=len(requested),
                series_sha256=sha(encode(list(map(asdict, requested)))),
                pairs=sum(len(t.controllers) for t in requested),
                traces=sum(len(t.controllers)*len(t.policies) for t in requested))


def fetch(binary, folder, task, model, prior, cache_only):
    path = folder / (task.key+".gz")
    hit = path.is_file()
    if hit:
        blob, proof = unpack(path.read_bytes())
    else:
        if cache_only:
            raise FileNotFoundError(path)
        outcome = subprocess.run([binary, *task.arguments()], capture_output=True,
                                 env={**os.environ, "TZ": TZ}, timeout=1800)
        if outcome.returncode:
            raise RuntimeError(f"{task.key}: {outcome.returncode}, {outcome.stderr[-1000:]!r}")
        blob, proof = outcome.stdout, outcome.stderr
    records = inspect(task, blob, proof, model, prior)
    if not hit:
        write_atomic(path, pack(blob, proof))
    link = dict(subject=task.subject, seed=task.seed, scenario=task.scenario, runs=len(records),
                profiles_sha256=sha(encode(json.loads(proof)["profiles"])), raw_sha256=sha(blob), manifest_sha256=sha(proof))
    return records, link, hit


def dependencies(group):
    if group in PLANS or group == "test":
        from deferral_fit import locked
        model = locked()
    else:
        model = None
    prior = None
    if group in PLANS:
        previous = predictions(group)
        prior = (previous, archive(group, previous, frozen()))
    return model, prior


def execute(group, binary, work, cache_only, probe):
    model, prior = dependencies(group)
    if model is None and SOURCE.read_bytes() != UNSET and binary == SELECTED:
        raise ValueError("Only the preselection build can generate training data")
    info = identity(group, signature(binary), model is not None)
    work.mkdir(parents=True, exist_ok=True)
    folder = work/group
    if not (work/(group+".json")).is_file() and folder.exists() and any(folder.iterdir()):
        raise ValueError("Refusing to trust an existing cache without a manifest")
    publish(work, group+".json", encode(info))
    folder.mkdir(exist_ok=True)
    expected = tasks(group)
    start, hits = monotonic(), 0
    rows, index = [], []
    for i, task in enumerate(expected, 1):
        try:
            records, link, hit = fetch(binary, folder, task, model, prior, cache_only)
        except Exception as error:
            raise RuntimeError(task.key) from error
        hits += int(hit)
        rows.extend(records)
        index.append(link)
        if i == 1 or i % 16 == 0 or i == len(expected):
            print(f"{group} {i}/{len(expected)} | {len(rows)} traces | {hits} cache | {monotonic()-start:.1f}s",
                  flush=True)
        if probe:
            return {}
    if info != identity(group, signature(binary), model is not None):
        raise ValueError("Sources changed during measurement")
    if len(rows) != info["traces"] or len(index) != info["tasks"]:
        raise ValueError("Incomplete trajectory collection")
    files = {group+".csv": table(rows, COLUMNS), group+"-links.csv": table(index, INDEX)}
    record = dict(**info, outputs={k: sha(v) for k, v in files.items()})
    return {**files, group+".json": encode(record)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("groups", nargs="+", choices=STAGES)
    parser.add_argument("--binary", type=Path)
    parser.add_argument("--work", type=Path, default=WORK)
    parser.add_argument("--folder", type=Path, default=FOLDER)
    parser.add_argument("--probe", action="store_true")
    parser.add_argument("--cache-only", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.probe and args.write:
        parser.error("A single probe cannot be published")
    for group in args.groups:
        binary = args.binary or (COLLECT if group in RANGES and group != "test" else SELECTED)
        results = execute(group, binary, args.work, args.cache_only, args.probe)
        if args.write:
            args.folder.mkdir(parents=True, exist_ok=True)
        for name, blob in results.items():
            if args.write:
                publish(args.folder, name, blob)
            if (args.folder/name).read_bytes() != blob:
                raise ValueError(f"Different measured result: {name}")


if __name__ == "__main__":
    main()
