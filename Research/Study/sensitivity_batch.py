"""TA-01 additional sensitivity rows. Require equal decisions for all and only common reference prefixes."""
from __future__ import annotations

import argparse
from dataclasses import asdict
import gzip
import json
import os
from pathlib import Path
import subprocess
from time import monotonic

from analyze import RESULTS
from campaign import BUILD, ROOT, write_atomic
from fork_runner import publish
from metrics import DAY, LENGTH, START, parse, score
from offset_original import REFERENCE as BRIDGE, at_revision
from prefix import HEADER, TZ, audit_history, sha
from prefix_controls import signature, verify
from prefix_series import encode
from regime_select import SWIFT
from sensitivity_direct import (DIGEST, HERE, LATE, PLANS, REFERENCE, WIDTH, controls, earlier, groups)
from transfer_prefix import BASELINE, VERIFIER, check_sources

OUTPUT = RESULTS / "TA01"
PRIMARY = "sensitivity-primary-control.json"
WORK = "sensitivity-reference"


def bridge():
    """Reduce only the explicit optional-variable wrapper with its nominal nil argument."""
    path = SWIFT/"Reference.swift"
    text = path.read_text()
    if text.encode() != at_revision(BRIDGE, path):
        raise ValueError("Unexpected revision of the shared reference bridge")
    nil = [
        ("            try decide(input, dynamicVariables: nil)\n        }\n\n"
         "        mutating func decide(_ input: Observation, dynamicVariables: TrioCustomOrefVariables?) "
         "throws -> BenchDecision {\n", ""),
        ("dynamicVariables ?? Self.variables(at: clock)", "Self.variables(at: clock)"),
        ("            let ratio = dynamicVariables == nil ? autosens.ratio : "
         "(determination.sensitivityRatio ?? autosens.ratio)\n", ""),
        ("factor: Double(ratio)", "factor: Double(autosens.ratio)"),
        ("        static func variables(at date: Date)", "        private static func variables(at date: Date)"),
    ]
    for before, after in nil:
        if text.count(before) != 1:
            raise ValueError("Different nominal reference implementation")
        text = text.replace(before, after)
    if text.encode() != at_revision(REFERENCE, path):
        raise ValueError("Reference bridge differs beyond the documented optional configuration")
    return sha(text.encode())


def identity(revision, key):
    names = ("SensitivityBatch.swift", "ReferenceBatch.swift", "Reference.swift", "StudyExport.swift",
             "Trial.swift", "Scenario.swift", "MealEvaluation.swift", "BenchSignals.swift")
    main = ROOT/"AlgorithmPackage/Study/main.swift"
    swift = [SWIFT/name for name in names] + [main]
    if any(at_revision(revision, p) != p.read_bytes() for p in swift):
        raise ValueError("Swift execution path changed since this program was built")
    marker = b"        private static func export("
    exports = [p.read_bytes().split(marker) for p in (SWIFT/"StudyExport.swift", SWIFT/"SensitivityBatch.swift")]
    if not all(len(pair) == 2 for pair in exports) or exports[0][1] != exports[1][1]:
        raise ValueError("Original and current CSV formats differ")
    programs = [HERE/name for name in ("SENSITIVITY_EXECUTION.md", "PREFIX.md", "sensitivity_direct.py",
                "sensitivity_batch.py", "prefix_controls.py", "prefix.py", "campaign.py", "metrics.py")]
    return dict(binary_sha256=key, revision=revision, tz=TZ, historical=REFERENCE, historical_binary=DIGEST,
                bridge=BRIDGE, nominal_sha256=bridge(), baseline=BASELINE, original_sources=73,
                inputs={str(p.relative_to(ROOT)): signature(p) for p in (*swift, VERIFIER, *programs)})


def primary(root, revision=None, digest=None):
    """Only build after auditing the upstream package and ten earlier direct histories."""
    build = revision is not None
    work = root/"sensitivity-build"
    program = work/"trio-study"
    key = signature(program)
    if build:
        if key != digest:
            raise ValueError("Unregistered verification executable")
        check_sources()
    else:
        saved = json.loads((OUTPUT/PRIMARY).read_bytes())
        revision = saved["revision"]
        if key != saved["binary_sha256"]:
            raise ValueError("Incompatible verification executable")
    spec = identity(revision, key)
    publish(work, "source.json", encode(spec))
    report = verify(root, work, 0, build)
    if (report["direct_binary"] != DIGEST or report["subject"] != 3 or report["seed"] != 4101
            or len(report["traces"]) != 10 or report["saved"]+report["calls"] != 10*LENGTH):
        raise ValueError("Wrong single-case controls")
    if identity(revision, signature(program)) != spec:
        raise ValueError("Changed inputs during the primary control")
    blob = encode(dict(**spec, control=report))
    if build:
        publish(OUTPUT, PRIMARY, blob)
    if (OUTPUT/PRIMARY).read_bytes() != blob:
        raise ValueError("Primary control not verified")
    return program, sha(blob)


def split(raw, size):
    parts = raw.split(HEADER)
    if len(parts) != size+1 or parts[0] or any(chunk.count(b"\n") != LENGTH for chunk in parts[1:]):
        raise ValueError("Incomplete output")
    return [HEADER+part for part in parts[1:]]


def audit(plan, planned, traces, evidence, peers):
    c = planned[0]
    doc = json.loads(evidence)
    classes, claimed = doc.pop("classes"), doc.pop("calls")
    expected = dict(arm="trio", subject=c.subject, seed=c.seed,
                    scenarios=[x.scenario for x in planned], policies=[x.policy for x in planned])
    if (doc != expected or type(claimed) is not int or len(planned) != WIDTH[plan] or planned not in groups(plan)
            or len(traces) != len(planned)):
        raise ValueError("Mixed or incomplete sensitivity group")
    records = [parse(data) for data in traces]
    tally = audit_history(records, classes)
    calls = sum(i*n for i, n in tally.items())
    if calls != claimed or not 0 < calls < LENGTH*len(planned):
        raise ValueError("Reference invocation count disagrees with independently reconstructed histories")
    scores = []
    for case, blob, history in zip(planned, traces, records, strict=True):
        row = score(case, blob)
        if row["stimuli"] != peers[case]:
            raise ValueError(f"{case.key}: unpaired stimulus")
        reviews = [r["step"] for r in history if r["review"] != "none"]
        expected = [] if plan == "stress" else list(range(START+DAY, LENGTH, DAY))
        if reviews != expected:
            raise ValueError(f"{case.key}: wrong synthetic review times")
        for r in history:
            t = r["step"] - START
            missing = case.scenario == "gap" and t >= 0 and 60 <= t % DAY < 108
            if ((r["cgm"] is None) != missing or (plan == "stress" and r["scale"] != 1.)):
                raise ValueError("Wrong gap timing or modified fixed profile")
        scores.append(row)
    if plan == "settings" and any(scores[i]["stimuli"] != scores[i+1]["stimuli"] for i in (0, 2)):
        raise ValueError("Different stimuli across review thresholds")
    summary = dict(subject=c.subject, seed=c.seed, calls=calls, saved=LENGTH*len(planned)-calls,
                   steps_by_width=[tally[n] for n in range(1, len(planned)+1)],
                   evidence_sha256=sha(evidence), traces=[row["sha256"] for row in scores])
    return scores, summary


def prepare(root, plan, program, check):
    work = root/WORK/plan
    peers = earlier(plan)
    expected = groups(plan)
    source = dict(group=plan, cases=[[asdict(c) for c in cell] for cell in expected], tz=TZ,
                  binary_sha256=signature(program), primary_sha256=check,
                  stimuli=sha(encode({c.key: v for c, v in peers.items()})))
    if not (work/"source.json").exists() and work.exists() and any(work.iterdir()):
        raise ValueError("Missing identity for existing outputs")
    work.mkdir(parents=True, exist_ok=True)
    publish(work, "source.json", encode(source))
    for name in ("traces", "histories"):
        (work/name).mkdir(exist_ok=True)
    return work, peers


def paths(work, cell):
    c = cell[0]
    history = work/"histories"/f"{c.subject}-{c.seed}.json"
    traces = [work/"traces"/(v.key+".csv.gz") for v in cell]
    return history, traces


def measure(plan, cell, program, work, peers, cache_only=True):
    history, files = paths(work, cell)
    hit = history.exists()
    c = cell[0]
    if hit:
        blobs = [gzip.decompress(p.read_bytes()) for p in files]
        evidence = history.read_bytes()
    else:
        if cache_only:
            raise FileNotFoundError(history)
        key = signature(program)
        result = subprocess.run([program, "sensitivity", plan, str(c.subject), str(c.seed)],
                                env={**os.environ, "TZ": TZ}, capture_output=True, timeout=21600)
        if result.returncode or signature(program) != key:
            raise RuntimeError(f"Sensitivity failure {result.returncode}: {result.stderr[-500:]!r}")
        blobs = split(result.stdout, WIDTH[plan])
        evidence = result.stderr
    rows, summary = audit(plan, cell, blobs, evidence, peers)
    if not hit:
        for path, data in zip(files, blobs, strict=True):
            if path.exists() and gzip.decompress(path.read_bytes()) != data:
                raise ValueError("Partial data differ from the new group")
            if not path.exists():
                write_atomic(path, gzip.compress(data, compresslevel=5, mtime=0))
        publish(history.parent, history.name, evidence)
    return rows, summary, hit


def compare(work, direct):
    compared = []
    for case, expected in direct.items():
        current = gzip.decompress((work/"traces"/(case.key+".csv.gz")).read_bytes())
        if current != expected:
            raise ValueError(f"{case.key}: discrepancy from the historical individual calculation")
        compared.append(dict(case=asdict(case), bytes_compared=len(current), sha256=sha(current)))
    return compared


def precheck(root, plan, build=False, warm=False):
    program, digest = primary(root)
    work, peers = prepare(root, plan, program, digest)
    first = groups(plan)[0]
    _, control, _ = measure(plan, first, program, work, peers, cache_only=not (build or warm))
    if warm:
        print(plan, "first control calculation only", control["calls"], "calls", flush=True)
        return
    direct, single = controls(root, plan)
    if list(direct) != first:
        raise ValueError("Wrong historical control group")
    matched = compare(work, direct)
    record = dict(plan=plan, primary_sha256=digest, previous_sha256=single, control=control, matched=matched,
                  source_sha256=signature(work/"source.json"), late=[asdict(c) for c in LATE[plan]])
    manifest = encode(record)
    path = OUTPUT/(plan+"-controls.json")
    if build:
        publish(OUTPUT, path.name, manifest)
    if path.read_bytes() != manifest:
        raise ValueError("Additional controls not confirmed")
    print(plan, len(matched), "direct controls verified", sum(x["bytes_compared"] for x in matched), "bytes", flush=True)
    return program, work, peers, sha(manifest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=("primary", *PLANS))
    parser.add_argument("--root", type=Path, default=BUILD)
    parser.add_argument("--revision")
    parser.add_argument("--digest")
    parser.add_argument("--first-only", action="store_true", help="Calculate first control only, no series")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    start = monotonic()
    if args.plan == "primary":
        if (args.first_only or args.write != bool(args.revision and args.digest)
                or bool(args.revision) != bool(args.digest)):
            parser.error("Building the primary check requires revision, digest and --write")
        executable, fingerprint = primary(args.root, args.revision, args.digest)
        print(f"Ten direct histories verified. {fingerprint}", flush=True)
    else:
        if args.revision or args.digest or args.first_only and args.write:
            parser.error("The additional series reads its identity from the completed primary controls")
        precheck(args.root, args.plan, args.write, args.first_only)
    print(f"{monotonic()-start:.1f}s", flush=True)
