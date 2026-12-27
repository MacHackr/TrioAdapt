"""TA-07. Independent closed-loop evaluation after the signed-off 672-case selection audit."""
from __future__ import annotations

import argparse
from dataclasses import asdict, replace
import json
import os
from pathlib import Path
import shutil
import subprocess
from time import monotonic

from analyze import RESULTS, MEAL_ARMS, MEAL_PLANS, dataset
from campaign import PRODUCT, ROOT, cases, write_atomic, write_summary
from fork_runner import publish, table
from inference import grouped, load
from meal_decisions import choices
from meal_freeze import BINARY, reproduce, swift, verify_replay
from meal_runner import GENERATED, OUTPUT as SELECTION, TZ, digest, encode
from metrics import LENGTH, START, score
from prefix import HEADER
from sensor_runner import pack, unpack

HERE = Path(__file__).parent
OUTPUT = RESULTS / "TA07"


def selected():
    data, preferred = reproduce(BINARY)
    index = preferred["index"]
    verify_replay(BINARY, SELECTION, data, index)
    if (GENERATED/"MealSelection.swift").read_bytes() != swift(index):
        raise ValueError("Selected weights differ from the audited memory comparison")
    return index


def inputs(key):
    files = [HERE/name for name in ("FORKS.md", "FORK_SELECTION.md", "coordination_runner.py", "meal_decisions.py",
                                     "meal_memory.py", "meal_forks.py", "metrics.py", "prefix.py")]
    files += [GENERATED/name for name in ("MealTrees.swift", "ForecastSelection.swift",
                                           "MealSelection.swift", "MealProfiles.swift")]
    files += [SELECTION/name for name in ("manifest.json", "replay.json")]
    files += [ROOT / "Research/Model/meal_design.py"]
    return {**{p.name: digest(p.read_bytes()) for p in files}, "trio-study": key}


def prepare(work, source, plan, index):
    binary, cache = work/"trio-study", work/plan
    cache.mkdir(parents=True, exist_ok=True)
    if not binary.exists():
        shutil.copy2(source, binary)
    if binary.read_bytes() != source.read_bytes():
        raise ValueError("Binary does not match the cache")
    metadata = dict(inputs=inputs(digest(binary.read_bytes())), tz=TZ, plan=plan, selected=index,
                    cases=[asdict(c) for c in cases(plan, MEAL_ARMS)])
    manifest = work/(plan+".json")
    if not manifest.exists() and not any(cache.iterdir()):
        write_atomic(manifest, encode(metadata))
    if not manifest.exists() or manifest.read_bytes() != encode(metadata):
        raise ValueError("Measurement inputs changed. Keep the existing results and use a separate cache")
    return binary, cache, metadata


def split(raw):
    parts = raw.split(HEADER)
    if parts[0] or len(parts) != len(MEAL_ARMS)+1 or any(r.count(b"\n") != LENGTH for r in parts[1:]):
        raise ValueError("Incomplete trajectory or changed CSV layout")
    return [HEADER + part for part in parts[1:]]


def identical_until_decision(baseline, new, events):
    first_change = next((t for t, _, level in events if level), LENGTH)
    # The first new virtual action can only affect the control outputs and the following plant states.
    if baseline[:first_change+1] != new[:first_change+1]:
        raise ValueError("Trajectory diverged before the first different action")
    if first_change < LENGTH:
        a, b = [rows[first_change+1].split(b",") for rows in (baseline, new)]
        # First interval nadir can already change; compare only pre-action columns.
        if a[:3] != b[:3] or a[4:13] != b[4:13]:
            raise ValueError("Information changed before the decision")


def audit(case, raw, evidence, reference, index):
    signals = json.loads(evidence)
    records = signals.pop("traces")
    if (signals != dict(subject=case.subject, seed=case.seed, scenario=case.scenario,
                        policy=case.policy, selected=index) or len(records) != len(MEAL_ARMS)):
        raise ValueError("Different case, number of arms or selected weights")
    rows, counts = {}, {}
    baseline = drive = None
    for arm, blob, item in zip(MEAL_ARMS, split(raw), records, strict=True):
        current = replace(case, arm=arm)
        events = item.pop("events")
        if item != {"arm": arm}:
            raise ValueError("Out-of-order measurement")
        event_bytes = encode(events)
        full, assessed = choices(current, index, blob, event_bytes)
        n = 12 if case.scenario == "unannounced" else 18
        if sum(assessed) != n or sum(full) != n+6:
            raise ValueError("Wrong number of meal opportunities")
        result = score(current, blob)
        lines = blob.splitlines()
        if arm == "combined":
            baseline, drive = lines, result["stimuli"]
            if reference is not None and (result["sha256"], drive) != (reference["sha256"], reference["stimuli"]):
                raise ValueError("Frozen TA-04 combination changed")
        if result["stimuli"] != drive:
            raise ValueError("Different exogenous series between meal choices")
        identical_until_decision(baseline, lines, events)
        rows[current] = result
        observed = [(t, level) for t, _, level in events if t >= START and level]
        days = [0]*6
        for t, _ in observed:
            days[(t-START)//288] += 1
        counts[current] = dict(**asdict(current), sha256=result["sha256"], stimuli=drive,
                               evidence_sha256=digest(event_bytes),
                               **{f"total_{i}": value for i, value in enumerate(full)},
                               **{f"assessed_{i}": value for i, value in enumerate(assessed)},
                               **{f"changed_d{d+1}": value for d, value in enumerate(days)},
                               opportunities=n, changed=len(observed),
                               first_change_min=(observed[0][0]-START)*5 if observed else None)
    return rows, counts


def measure(binary, cache, case, ref, index, cached_only):
    path = cache / f"{case.key}.gz"
    hit = path.exists()
    if not hit:
        if cached_only:
            raise FileNotFoundError(path)
        result = subprocess.run([binary, "coordinated", str(case.subject), str(case.seed), case.scenario, case.policy],
                                env={**os.environ, "TZ": TZ}, capture_output=True, timeout=300)
        if result.returncode:
            raise RuntimeError(f"{case.key}: {result.stderr[-500:]!r}")
        raw, evidence = result.stdout, result.stderr
    else:
        raw, evidence = unpack(path.read_bytes())
    rows, counts = audit(case, raw, evidence, ref, index)
    if not hit:
        write_atomic(path, pack(raw, evidence))
    return rows, counts, hit


def execute(args, plan, index):
    binary, cache, info = prepare(args.cache, args.binary, plan, index)
    baseline = None if plan == "coordination" else dataset(plan, "combined")
    planned = cases(plan, ["combined"])
    print(plan, len(planned), "x", len(MEAL_ARMS), info["inputs"]["trio-study"], flush=True)
    start, results, events, hits = monotonic(), {}, {}, 0
    for i, case in enumerate(planned, 1):
        try:
            ref = baseline[case] if baseline is not None else None
            rows, counts, hit = measure(binary, cache, case, ref, index, args.cache_only)
        except Exception as error:
            raise RuntimeError(f"Failed at {case.key}") from error
        results.update(rows)
        events.update(counts)
        hits += int(hit)
        if i == 1 or i % 20 == 0 or i == len(planned):
            print(plan, f"{i}/{len(planned)} {monotonic()-start:.1f}s {len(results)} trials {hits} cache entries", flush=True)
    if info != prepare(args.cache, args.binary, plan, index)[2]:
        raise ValueError("Changed inputs during measurements")
    ordered = cases(plan, MEAL_ARMS)
    if results.keys() != set(ordered) or events.keys() != results.keys():
        raise ValueError("Missing or repeated arms")
    name = plan+"-"+"-".join(MEAL_ARMS)+".csv"
    scratch = args.cache/name
    write_summary(scratch, [results[case] for case in ordered])
    all_values = load(scratch, ordered)
    for arm in MEAL_ARMS[1:]:
        grouped(plan, all_values, arm, "combined")
    raw, actions = scratch.read_bytes(), table([events[c] for c in ordered])
    manifest = dict(inputs=info["inputs"], plan=plan, selected=index, tz=TZ, trials=len(results),
                    sha256=digest(raw), events_sha256=digest(actions), design_sha256=digest(encode(info)))
    args.output.mkdir(exist_ok=True, parents=True)
    publish(args.output, name, raw)
    publish(args.output, plan+"-choices.csv", actions)
    publish(args.output, plan+"-manifest.json", encode(manifest))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, default=PRODUCT)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--plans", nargs="+", choices=MEAL_PLANS, default=MEAL_PLANS)
    parser.add_argument("--cache-only", action="store_true")
    args = parser.parse_args()
    index = selected()
    for plan in args.plans:
        execute(args, plan, index)


if __name__ == "__main__":
    main()
