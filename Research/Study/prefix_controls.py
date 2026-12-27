"""Prove all 30 prefix controls equivalent to the original per-case executables."""
from __future__ import annotations

import argparse
from dataclasses import asdict, replace
import gzip
import json
from pathlib import Path
import time

from analyze import RESULTS, dataset
from campaign import BUILD, write_atomic, write_summary, run_one
from checkpoint import BINARIES, verified
from prefix import TZ, audit, batch, execute, sha, split

PROBES = (("trio", 3, 4101), ("trio", 201, 9101), ("sigmoid", 3, 4101))
ORIGINALS = ("TA01", "TA04", "TA02")
BASE_BINARY = "43b7b4edab54638258419bf88db4950cf2048ba50a46fceb49209d102523bdfb"


def signature(path):
    return sha(path.read_bytes())


def original(root, index, build=False):
    """Check all manifests. The first two controls are part of the unaltered single-case studies."""
    cases = batch(*PROBES[index])
    work = root / ("confirm", "validation", "prefix-single")[index]
    code = ORIGINALS[index]
    if index < 2:
        if verified(work, ("primary", "validation")[index], "trio", code)[:10] != cases:
            raise ValueError(f"{code}: different single-case plan")
    else:
        binary = root / "dynamic/trio-study"
        spec = dict(binary_sha256=signature(binary), tz=TZ, cases=[asdict(c) for c in cases])
        if spec["binary_sha256"] != BINARIES[code]:
            raise ValueError("Wrong single-case control binary")
        manifest = work / "controls.json"
        if build:
            cache = work / "traces"
            cache.mkdir(parents=True, exist_ok=True)
            if not manifest.exists() and not any(cache.iterdir()):
                write_atomic(manifest, json.dumps(spec, indent=2).encode())
        if json.loads(manifest.read_bytes()) != spec:
            raise ValueError("Unverified single-case control provenance")
        if build:
            rows = []
            for c in cases:
                row, cached = run_one(binary, cache, c)
                print("single", c.key, "cached" if cached else "computed", flush=True)
                rows.append(row)
            if signature(binary) != BINARIES[code]:
                raise ValueError("Control binary changed")
            write_summary(work / "controls.csv", rows)
    return [gzip.decompress((work / "traces" / (c.key + ".csv.gz")).read_bytes()) for c in cases]


def verify(root, folder, index, build=False):
    arm, subject, seed = PROBES[index]
    cases = batch(arm, subject, seed)
    controls = original(root, index, build)
    base = folder / "probes" / f"{arm}-{subject}-{seed}"
    csv, meta = base.with_suffix(".csv"), base.with_suffix(".json")
    if build and not (csv.exists() and meta.exists()):
        base.parent.mkdir(parents=True, exist_ok=True)
        traces, evidence = execute(folder / "trio-study", cases)
        audit(cases, traces, evidence)
        write_atomic(csv, b"".join(traces))
        write_atomic(meta, evidence)
    traces, evidence = split(csv.read_bytes()), meta.read_bytes()
    rows, summary = audit(cases, traces, evidence)
    plan = "validation" if subject == 201 else "primary"
    peers = dataset(plan, "combined")
    for c, direct, shared, row in zip(cases, controls, traces, rows, strict=True):
        if shared != direct:
            raise ValueError(f"Different individual trace: {c.key}")
        if peers[replace(c, arm="combined")]["stimuli"] != row["stimuli"]:
            raise ValueError(f"Unpaired exposure vs predictive run: {c.key}")
    summary["direct_binary"] = BINARIES[ORIGINALS[index]]
    summary["bytes_compared"] = sum(map(len, controls))
    return summary


def collect(root, folder, build=False, single=None):
    binary = folder / "trio-study"
    fingerprint = signature(binary)
    if folder == BUILD / "prefix" and fingerprint != BASE_BINARY:
        raise ValueError("Unexpected archived prefix binary")
    summaries = []
    start = time.monotonic()
    for i, key in enumerate(PROBES):
        if single is not None and i != single:
            continue
        summary = verify(root, folder, i, build)
        summaries.append(summary)
        print(key, f"{time.monotonic()-start:.1f}s", summary["calls"], "calls,",
              summary["saved"], "duplicates avoided", flush=True)
    if fingerprint != signature(binary):
        raise ValueError("Executable changed during controls")
    return {"binary_sha256": fingerprint, "tz": TZ, "controls": summaries,
            "audit_sha256": signature(Path(__file__).with_name("prefix.py")),
            "controls_sha256": signature(Path(__file__)),
            "calls": sum(b["calls"] for b in summaries), "saved": sum(b["saved"] for b in summaries)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=BUILD)
    parser.add_argument("--batch", type=Path, default=BUILD / "prefix")
    parser.add_argument("--build", action="store_true", help="Run missing control cases")
    parser.add_argument("--single", type=int, choices=range(len(PROBES)), help="Inspect only; cannot publish")
    parser.add_argument("--output", type=Path, default=RESULTS / "TA02/prefix-controls.json")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.single is not None and args.write:
        parser.error("Cannot release incomplete controls")
    result = collect(args.root, args.batch, args.build, args.single)
    if args.single is None:
        data = (json.dumps(result, indent=2, sort_keys=True)+"\n").encode()
        if args.write and not args.output.exists():
            args.output.parent.mkdir(exist_ok=True, parents=True)
            write_atomic(args.output, data)
        if args.output.read_bytes() != data:
            raise ValueError("Control results differ from the earlier audit")
        print("30/30 complete traces identical, all observation histories reproduced.")


if __name__ == "__main__":
    main()
