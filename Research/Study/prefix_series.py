"""Resume a fully controlled exact-prefix study. Each completed batch has a separate integrity record."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict, replace
import gzip
from itertools import groupby
import json
from pathlib import Path
import shutil
from time import monotonic

from analyze import RESULTS, dataset
from campaign import BUILD, cases, write_atomic, write_summary
from fork_runner import table
from inference import load
from prefix import TZ, WIDTH, audit, batch, execute, sha
from prefix_controls import BASE_BINARY, collect, signature

HERE = Path(__file__).parent
PLANS = {"primary": ("sigmoid", "TA02"), "coordination": ("trio", "TA07")}


def encode(record):
    return (json.dumps(record, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()


def blocks(plan):
    arm, _ = PLANS[plan]
    planned = cases(plan, [arm])
    groups = []
    for (subject, seed), members in groupby(planned, lambda c: (c.subject, c.seed)):
        ten = list(members)
        if ten != batch(arm, subject, seed):
            raise ValueError("Unexpected group composition")
        groups.append(ten)
    if len(groups) != (32 if plan == "primary" else 8) or len(set(planned)) != len(planned):
        raise ValueError("Expected complete group design")
    return groups


def approved(plan, product, root, output):
    source = product/"trio-study"
    key = signature(source)
    controls = output/"prefix-controls.json"
    if plan == "primary" and output.resolve() == (RESULTS/"TA02").resolve() and key != BASE_BINARY:
        raise ValueError("Unexpected executable for archived TA-02 sigmoid controls")
    # Repeat the byte comparisons, history reconstruction and manifest checks.
    result = collect(root, product)
    if (len(result["controls"]) != 3 or result["binary_sha256"] != key or
            controls.read_bytes() != encode(result)):
        raise ValueError("All 30 direct control comparisons must pass before starting")
    return key, signature(controls)


def prepare(work, product, plan, planned, key, controls):
    binary, traces, histories = work/"trio-study", work/"traces", work/"histories"
    traces.mkdir(parents=True, exist_ok=True)
    histories.mkdir(exist_ok=True)
    if not binary.exists():
        shutil.copy2(product/"trio-study", binary)
    if signature(binary) != key:
        raise ValueError("Wrong binary in shared-prefix cache")
    files = ("PREFIX.md", "prefix.py", "prefix_controls.py", "prefix_series.py", "metrics.py")
    content = dict(plan=plan, tz=TZ, binary_sha256=key, controls_sha256=controls,
                   inputs={name: signature(HERE/name) for name in files},
                   cases=[asdict(c) for group in planned for c in group])
    manifest = work/"prefix-manifest.json"
    if not manifest.exists() and not any(traces.iterdir()) and not any(histories.iterdir()):
        write_atomic(manifest, encode(content))
    if not manifest.exists() or manifest.read_bytes() != encode(content):
        raise ValueError("Unexpected cache contents, case list or study revision")
    return binary, traces, histories


def paths(group, traces, histories):
    c = group[0]
    stem = f"{c.arm}-{c.subject}-{c.seed}"
    return ([traces / f"{case.key}.csv.gz" for case in group],
            histories / f"{stem}.json", histories / f"{stem}.audit.json")


def concordant(rows, group, peers):
    arms = {c.arm for c in peers}
    if not arms:
        raise ValueError("No matching predictive series")
    for row, case in zip(rows, group, strict=True):
        if any(peers[replace(case, arm=arm)]["stimuli"] != row["stimuli"] for arm in arms):
            raise ValueError(f"{case.key}: unpaired exogenous series")


def measure(group, files, peers, cached_only=False):
    binary, traces, histories = files
    outputs, evidence, marker = paths(group, traces, histories)
    cached = marker.exists()
    if cached:
        raw = [gzip.decompress(p.read_bytes()) for p in outputs]
        meta = evidence.read_bytes()
    elif cached_only:
        raise FileNotFoundError(marker)
    else:
        raw, meta = execute(binary, group)
    rows, summary = audit(group, raw, meta)
    concordant(rows, group, peers)
    if cached:
        if marker.read_bytes() != encode(summary):
            raise ValueError(f"Cached group disagrees with audited measurements: {marker}")
    else:
        # A marker commits all ten cases, preventing any partial group from entering an analysis.
        for path, data in zip(outputs, raw, strict=True):
            if path.exists() and gzip.decompress(path.read_bytes()) != data:
                raise ValueError("Existing unfinished batch has different trace bytes")
            write_atomic(path, gzip.compress(data, compresslevel=5, mtime=0))
        if evidence.exists() and evidence.read_bytes() != meta:
            raise ValueError("Existing unfinished batch has different history bytes")
        write_atomic(evidence, meta)
        write_atomic(marker, encode(summary))
    return rows, summary, cached


def profiles(planned, files):
    for subject, entries in groupby(planned, lambda group: group[0].subject):
        whole = list(entries)
        if not all(paths(group, *files[1:])[-1].is_file() for group in whole):
            return
        yield subject, whole


def run(groups, files, peers, jobs):
    start = monotonic()
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = {pool.submit(measure, group, files, peers): group for group in groups}
        for n, done in enumerate(as_completed(futures), 1):
            _, summary, hit = done.result()
            first = futures[done][0]
            print(f"{n}/{len(groups)} {monotonic()-start:.1f}s {first.subject}/{first.seed}",
                  summary["calls"], "calls", "cached" if hit else "computed", flush=True)


def publish(work, groups, files, peers, plan, output, finish, key, controls):
    complete = [group for _, profile in profiles(groups, files) for group in profile]
    if not complete or (finish and complete != groups):
        raise ValueError("Incomplete series. Checkpoint only consecutive full profiles")
    name = plan+"-"+PLANS[plan][0]
    final, interim = output/(name+".csv"), output/(name+".partial.csv")
    if final.exists() and not finish:
        raise ValueError("Cannot replace completed series with partial results")
    results, details = [], []
    for group in complete:
        rows, summary, _ = measure(group, files, peers, True)
        results += rows
        details.append(summary)
    if signature(files[0]) != key:
        raise ValueError("Changed binary")
    checked = work/(name+".rescored.csv")
    write_summary(checked, results)
    load(checked, [case for group in complete for case in group])
    data = checked.read_bytes()
    if data != table(results) or (interim.exists() and not data.startswith(interim.read_bytes())):
        raise ValueError("Results diverge from earlier checkpoint")
    if finish:
        counts = {"binary_sha256": key, "controls_sha256": controls,
                  "measurements_sha256": sha(data), "batches": details,
                  "total": sum(r["calls"]+r["saved"] for r in details),
                  "calls": sum(r["calls"] for r in details), "saved": sum(r["saved"] for r in details)}
        record = output/(name+"-history.json")
        if ((final.exists() and final.read_bytes() != data) or (record.exists() and record.read_bytes() != encode(counts))):
            raise ValueError("Previously completed study has changed")
        write_atomic(record, encode(counts))
        write_atomic(interim, data)
        interim.replace(final)
    else:
        write_atomic(interim, data)
    print(f"{name} | {len(results)}/{len(groups)*WIDTH} | {'final' if finish else 'partial'} | {sha(data)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=PLANS)
    parser.add_argument("action", choices=("run", "check", "finish"))
    parser.add_argument("--root", type=Path, default=BUILD)
    parser.add_argument("--product", type=Path, required=True, help="Directory holding the executable and 30 probes")
    parser.add_argument("--cache", type=Path, required=True, help="Separate directory for study output")
    parser.add_argument("--output", type=Path, help="A study-specific destination that already contains prefix-controls.json")
    parser.add_argument("--jobs", type=int, default=1, choices=range(1, 5))
    parser.add_argument("--subjects", nargs="+", type=int, help="Run complete disjoint subjects for a split campaign")
    args = parser.parse_args()
    if args.subjects and args.action != "run":
        parser.error("Publish only the complete ordered design")
    output = args.output or RESULTS/PLANS[args.plan][1]
    groups = blocks(args.plan)
    key, controls = approved(args.plan, args.product, args.root, output)
    files = prepare(args.cache, args.product, args.plan, groups, key, controls)
    if args.plan == "primary":
        peers = dataset("primary", "combined")
    else:
        arms = ("combined", "constant", "current", "memory")
        peers = load(output / ("coordination-"+"-".join(arms)+".csv"), cases(args.plan, arms))
    if args.action == "run":
        selected = groups
        if args.subjects:
            if set(args.subjects) - {group[0].subject for group in groups}:
                parser.error("Subjects outside the study design")
            selected = [group for group in groups if group[0].subject in args.subjects]
        run(selected, files, peers, args.jobs)
    else:
        publish(args.cache, groups, files, peers, args.plan, output, args.action == "finish", key, controls)
    if files != prepare(args.cache, args.product, args.plan, groups, key, controls):
        raise ValueError("Inputs changed during study")


if __name__ == "__main__":
    main()
