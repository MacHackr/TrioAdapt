"""TA-11 fixed reference. Publish only verified whole profiles and preserve both initial conditions."""
from __future__ import annotations

import argparse
from dataclasses import asdict
import gzip
import json
from pathlib import Path
import re
import subprocess
from time import monotonic

from campaign import BUILD, ROOT, cases, run_one, write_atomic
from fork_runner import publish, table
from inference import load
from metrics import Case, LENGTH, parse, score
from offset_check import CLOCKS, validate_tape
from offset_runner import OUTPUT, expected
from prefix import TZ, WIDTH, batch, sha
from prefix_controls import signature, verify
from prefix_series import encode, measure, prepare, profiles, run
from regime_reference import SUBSETS, recovery
from regime_select import SWIFT
from transfer_prefix import BASELINE, VERIFIER, check_sources

HERE = Path(__file__).parent
REFERENCE = "4b94387c0887cd6559b6241ca233325862b35d51"
SPOTS = (Case("trio", 401, 9301, "up", "fixed"), Case("trio", 404, 9302, "down", "standard"))
NAME = "offset-trio"


def blocks():
    groups = [batch("trio", subject, seed) for subject in CLOCKS for seed in (9301, 9302)]
    planned = [c for group in groups for c in group]
    if planned != cases("offset", ["trio"]) or len(set(planned)) != 80 or not set(SPOTS) <= set(planned):
        raise ValueError("Unexpected original offset design")
    return groups


def at_revision(revision, file):
    """Read from Git instead of trusting an unstaged working tree."""
    if not re.fullmatch(r"[a-f0-9]{40}", revision):
        raise ValueError("Full source revision required")
    return subprocess.check_output(["git", "show", f"{revision}:{file.relative_to(ROOT)}"], cwd=ROOT)


def foundation(revision, digest):
    if not re.fullmatch(r"[a-f0-9]{64}", digest):
        raise ValueError("Full binary digest required")
    reference = SWIFT/"Reference.swift"
    if at_revision(REFERENCE, reference) != reference.read_bytes():
        raise ValueError("The common post-TA-02 reference bridge changed")
    files = ("OffsetTrial.swift", "ReferenceBatch.swift", "Reference.swift", "StudyExport.swift",
             "TransferTrial.swift", "Hovorka.swift", "Generated/OffsetProfiles.swift")
    if any(at_revision(revision, SWIFT/name) != (SWIFT/name).read_bytes() for name in files):
        raise ValueError("Swift reference route changed since the executable was built")
    inputs = [HERE/name for name in ("OFFSET.md", "PREFIX.md", "offset_original.py", "offset_check.py",
              "prefix.py", "prefix_controls.py", "prefix_series.py", "metrics.py", "campaign.py",
              "regime_reference.py", "transfer_prefix.py")]
    inputs += [SWIFT/name for name in files] + [VERIFIER]
    return dict(revision=revision, binary_sha256=digest, upstream=BASELINE, original_sources=73, tz=TZ,
                bridge=REFERENCE, inputs={str(p.relative_to(ROOT)): signature(p) for p in inputs},
                followup=[asdict(c) for c in SPOTS])


def prepare_files(root, info):
    folder, source = root/"offset-reference", root/"regime-reference"
    if signature(source/"trio-study") != info["binary_sha256"]:
        raise ValueError("Unverified offset binary")
    if not (folder/"foundation.json").exists() and folder.exists() and any(folder.iterdir()):
        raise ValueError("Unexpected pre-existing files in TA-11 cache")
    folder.mkdir(parents=True, exist_ok=True)
    identity = encode(info)
    publish(folder, "foundation.json", identity)
    return prepare(folder, source, "offset", blocks(), info["binary_sha256"], sha(identity))


def required_controls(summaries):
    if ([(r["arm"], r["subject"], r["seed"]) for r in summaries] != [("trio", 3, 4101), ("trio", 201, 9101)]
            or any(len(r["traces"]) != WIDTH or r["calls"] + r["saved"] != WIDTH*LENGTH for r in summaries)):
        raise ValueError("Incomplete TA-11 controls")


def controls(root, info, build):
    if build:
        check_sources()
    files = prepare_files(root, info)
    summaries = []
    start = monotonic()
    for i in (0, 1):
        summary = verify(root, files[0].parent, i, build)
        summaries.append(summary)
        print(f"control {i+1}/2 {monotonic()-start:.1f}s", summary["calls"], "calls", flush=True)
    required_controls(summaries)
    blob = encode(dict(**info, controls=summaries))
    path = OUTPUT/"prefix-controls.json"
    if build:
        OUTPUT.mkdir(parents=True, exist_ok=True)
        publish(OUTPUT, path.name, blob)
    if path.read_bytes() != blob or signature(files[0]) != info["binary_sha256"]:
        raise ValueError("Unverified reference prechecks")
    return files, sha(blob)


def compare(case, direct, shared):
    if direct != shared:
        raise ValueError(f"{case.key}: difference in additional single-run control")
    return dict(case=case.key, sha256=sha(direct), bytes_compared=len(direct))


def spots(files, build):
    program, traces, histories = files
    folder = program.parent/"direct"
    marker = histories/"trio-401-9301.audit.json"
    if not marker.is_file():
        raise ValueError("The first reference measurement must be complete before direct checks")
    if build:
        folder.mkdir(exist_ok=True)
        for c in SPOTS:
            _, hit = run_one(program, folder, c)
            print(c.key, "cache" if hit else "computed", flush=True)
    checks = []
    for c in SPOTS:
        filename = c.key+".csv.gz"
        data = gzip.decompress((folder/filename).read_bytes())
        score(c, data)
        validate_tape(c, parse(data))
        if not build or (traces/filename).exists():
            checks.append(compare(c, data, gzip.decompress((traces/filename).read_bytes())))
    return checks


def consecutive(planned, files, finish):
    complete = [g for _, profile in profiles(planned, files) for g in profile]
    if not complete or (finish and complete != planned):
        raise ValueError("Whole paired profiles in order required, all four for the final release")
    return complete


def checkpoint(files, peers, finish, info, prechecks):
    groups = consecutive(blocks(), files, finish)
    final, interim = OUTPUT/(NAME+".csv"), OUTPUT/(NAME+".partial.csv")
    if final.exists() and not finish:
        raise ValueError("Cannot replace the completed series")
    measurements, batches, periods = [], [], []
    for group in groups:
        rows, summary, _ = measure(group, files, peers, True)
        batches.append(summary)
        for c, row in zip(group, rows, strict=True):
            raw = gzip.decompress((files[1]/(c.key+".csv.gz")).read_bytes())
            history = parse(raw)
            validate_tape(c, history)
            if sha(raw) != row["sha256"]:
                raise ValueError("Raw reference data changed")
            if c.scenario in SUBSETS:
                periods.append(recovery(c, history))
            measurements.append(row)
    data = table(measurements)
    tmp = files[0].parent/(NAME+".rescored.csv")
    write_atomic(tmp, data)
    load(tmp, [c for g in groups for c in g])
    if interim.exists() and not data.startswith(interim.read_bytes()):
        raise ValueError("Disagreement with published checkpoint")
    if finish:
        followup = spots(files, False)
        used, saved = (sum(r[k] for r in batches) for k in ("calls", "saved"))
        if used+saved != 80*LENGTH or len(followup) != 2 or len(periods) != 32:
            raise ValueError("Incomplete history or direct controls")
        after = table(periods)
        report = dict(revision=info["revision"], binary_sha256=info["binary_sha256"], controls_sha256=prechecks,
                      measurements_sha256=sha(data), recovery_sha256=sha(after), batches=batches, followup=followup,
                      total=used+saved, calls=used, saved=saved, series_sha256=signature(Path(__file__)))
        if final.exists() and final.read_bytes() != data:
            raise ValueError("Completed series has changed")
        publish(OUTPUT, NAME+"-recovery.csv", after)
        publish(OUTPUT, NAME+"-history.json", encode(report))
    write_atomic(interim, data)
    if finish:
        interim.replace(final)
    print(f"{NAME} | {len(measurements)}/80 | {'final' if finish else 'partial'} | {sha(data)}", flush=True)


def predictors(info):
    meta = json.loads((OUTPUT/"predictors.json").read_bytes())
    path = OUTPUT/"predictors.csv"
    if meta["binary_sha256"] != info["binary_sha256"] or signature(path) != meta["outputs"][path.name]:
        raise ValueError("Predictor executable or results differ from TA-11")
    return load(path, expected())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("controls", "run", "spots", "check", "finish"))
    parser.add_argument("--root", type=Path, default=BUILD)
    parser.add_argument("--revision")
    parser.add_argument("--digest")
    parser.add_argument("--subjects", nargs="+", type=int, choices=CLOCKS)
    args = parser.parse_args()
    build = args.action == "controls"
    if args.subjects and args.action != "run":
        parser.error("Publish the complete ordered design only")
    if build:
        if not args.revision or not args.digest:
            parser.error("Controls need the committed revision and binary SHA-256")
        info = foundation(args.revision, args.digest)
    else:
        if args.revision or args.digest:
            parser.error("Read build identity from completed controls")
        report = json.loads((OUTPUT/"prefix-controls.json").read_bytes())
        info = foundation(report["revision"], report["binary_sha256"])
    files, prechecks = controls(args.root, info, build)
    if args.action == "spots":
        spots(files, True)
    elif not build:
        peers = predictors(info)
        if args.action == "run":
            groups = [g for g in blocks() if not args.subjects or g[0].subject in args.subjects]
            run(groups, files, peers, 1)
        else:
            checkpoint(files, peers, args.action == "finish", info, prechecks)
    if (files != prepare_files(args.root, info)
            or info != foundation(info["revision"], info["binary_sha256"])):
        raise ValueError("Changed inputs during TA-11")


if __name__ == "__main__":
    main()
