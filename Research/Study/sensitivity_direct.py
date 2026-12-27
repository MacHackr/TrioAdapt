"""Independent, single-case TA-01 controls for the two amended sensitivity series only."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict, replace
import gzip
from pathlib import Path
from time import monotonic

from analyze import dataset
from campaign import BUILD, cases, run_one
from checkpoint import BINARIES
from fork_runner import publish
from metrics import Case
from prefix import TZ, sha
from prefix_controls import signature
from prefix_series import encode

PLANS = ("stress", "settings")
WIDTH = dict(stress=16, settings=4)
LATE = dict(stress=[Case("trio", 10, 5102, s, "fixed") for s in ("gap", "compression")],
            settings=[Case("trio", 10, 6102, "down", "lenient")])
HERE = Path(__file__).parent
REFERENCE = "40664087d1d816cb9a429cbafd20d9551df3af57"
DIGEST = "8653b1136eb6d8e9b0a83db2b29af9f2c62b1903c94e3502f82aba2dc50664ad"


def groups(plan):
    ordered = cases(plan, ("trio",))
    size = WIDTH[plan]
    if len(ordered) != 16*size:
        raise ValueError(f"{plan}: wrong denominator")
    split = [ordered[i:i+size] for i in range(0, len(ordered), size)]
    for group in split:
        if len({(c.subject, c.seed, c.arm, c.option) for c in group}) != 1 or len(set(group)) != size:
            raise ValueError(f"{plan}: incorrect group")
    return split


def earlier(plan):
    base = dataset(plan, "ablation")
    result = {}
    for c in cases(plan, ("trio",)):
        a, b = [base[replace(c, arm=k)] for k in ("adapt", "ablation")]
        if a["stimuli"] != b["stimuli"]:
            raise ValueError(f"Unpaired exposure for {c.key}")
        result[c] = a["stimuli"]
    return result


def program(root, plan, late):
    executable = root/"pilot-v4/trio-study"
    key = signature(executable)
    if key != DIGEST or key != BINARIES["TA01"]:
        raise ValueError("Historical control program differs from the primary study")
    planned = LATE[plan] if late else groups(plan)[0]
    if late and not (root/"sensitivity-reference"/plan/"series.json").exists():
        raise ValueError("Late check must follow the start of its reference series")
    spec = dict(plan=plan, late=late, cases=[asdict(c) for c in planned], revision=REFERENCE,
                binary_sha256=key, tz=TZ, protocol=signature(HERE/"SENSITIVITY_EXECUTION.md"),
                harness=signature(Path(__file__)))
    folder = root/"sensitivity-direct"/plan/("late" if late else "early")
    return executable, planned, spec, folder


def controls(root, plan, late=False, jobs=1, build=False):
    executable, planned, spec, folder = program(root, plan, late)
    expected = earlier(plan)
    cache = folder/"traces"
    path = folder/"source.json"
    if build:
        if cache.exists() and any(cache.iterdir()) and not path.is_file():
            raise ValueError("Missing identity for existing direct traces")
        cache.mkdir(parents=True, exist_ok=True)
        publish(folder, path.name, encode(spec))
    if path.read_bytes() != encode(spec):
        raise ValueError("Control identity changed")
    if build:
        start = monotonic()
        with ThreadPoolExecutor(max_workers=jobs) as pool:
            submitted = {pool.submit(run_one, executable, cache, c): c for c in planned}
            for i, future in enumerate(as_completed(submitted), 1):
                c = submitted[future]
                result, hit = future.result()
                if result["stimuli"] != expected[c]:
                    raise ValueError(f"{c.key}: stimulus mismatch")
                print(f"{plan} {i}/{len(planned)} {monotonic()-start:.1f}s {c.key} {'cache' if hit else 'computed'}",
                      flush=True)
    data = {}
    for c in planned:
        blob = gzip.decompress((cache/(c.key+".csv.gz")).read_bytes())
        row, hit = run_one(executable, cache, c)
        if not hit or sha(blob) != row["sha256"] or row["stimuli"] != expected[c]:
            raise ValueError(f"{c.key}: changed data")
        data[c] = blob
    if program(root, plan, late) != (executable, planned, spec, folder):
        raise ValueError("Program inputs changed")
    manifest = encode(dict(**spec, traces={c.key: sha(blob) for c, blob in data.items()}))
    if build:
        publish(folder, "verified.json", manifest)
    if (folder/"verified.json").read_bytes() != manifest:
        raise ValueError("Single-case control evidence changed")
    return data, sha(manifest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plans", nargs="+", choices=PLANS)
    parser.add_argument("--root", type=Path, default=BUILD)
    parser.add_argument("--late", action="store_true")
    parser.add_argument("--jobs", type=int, default=1, choices=range(1, 5))
    parser.add_argument("--build", action="store_true")
    args = parser.parse_args()
    for plan in args.plans:
        result, digest = controls(args.root, plan, args.late, args.jobs, args.build)
        print(f"{plan} | {len(result)} separate full historical trajectories | {digest}", flush=True)
