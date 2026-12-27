"""Independent per-step audits for the preselected TA-10b policies and all untouched test histories."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from time import monotonic

from campaign import write_atomic
from fork_runner import publish, table
from metrics import LENGTH
from prefix import sha
from prefix_series import encode
from regime_check import check_trace, split
from regime_episodes import episode
from regime_feedback import CELLS, OUTPUT, validate
from regime_scan import BINARY, HERE, WORK, execute, prepare, scan
from regime_select import prerequisites, selected
from regime_selection import provisional
from sensor_runner import pack, unpack


def variants(group, index):
    arms = [("control", -1), ("joint", index)]
    if group != "search":
        arms.extend([("long", index), ("zero", index)])
    return tuple(arms)


def provenance(group, info, index, folder):
    files = [HERE/name for name in ("regime_check.py", "regime_verify.py", "regime_selection.py",
                                     "regime_episodes.py", "regime_tracking.py", "metrics.py",
                                     "sensor_runner.py", "regime_filter.py", "regime_portable.py")]
    if group in ("search", "test"):
        files.append(folder/"search.json")
    if group == "test":
        files += [folder/"choice.json", folder/"audit.json", HERE/"regime_freeze.py"]
    return dict(**info, response=index, arms=[list(a) for a in variants(group, index)],
                verifiers={p.name: sha(p.read_bytes()) for p in files})


def trial(binary, directory, s, seed, variant, model, choice, require):
    path = directory/f"{s}-{seed}-{variant[0]}-{variant[1]}.gz"
    hit = path.exists()
    if hit:
        raw, proof = unpack(path.read_bytes())
    else:
        if require:
            raise FileNotFoundError(path)
        raw, proof = execute(binary, s, seed, variant)
    doc = json.loads(proof)
    summaries = validate(s, seed, doc, variants=[variant])
    bundle = []
    for data, summary in zip(split(raw), summaries, strict=True):
        check, rows = check_trace(data, doc, summary, model, choice)
        event = episode(rows, doc["design"], summary)
        bundle.append((summary, check, event))
    if not hit:
        write_atomic(path, pack(raw, proof))
    return bundle, hit, doc["profiles"]


def matched(bundle, profiles):
    checks = [r[1] for arm in bundle.values() for r in arm]
    if (len({r["stimuli"] for r in checks}) != 1
            or any(p != profiles[0] for p in profiles[1:]) or len(profiles) != len(bundle)):
        raise ValueError("Different tasks or settings within a history")
    for cells in bundle.values():
        if [(r[1]["meal"], r[1]["review"]) for r in cells] != list(CELLS):
            raise ValueError("Missing or repeated intervention")
        for i in (0, 2):
            if cells[i][1]["before_review"] != cells[i+1][1]["before_review"]:
                raise ValueError("Profile review influenced earlier observations")
    return [arm[i] for i in range(len(CELLS)) for arm in bundle.values()]


def history(binary, directory, s, seed, group, index, expected, model, choice, require):
    if group == "pilot":
        scanned, _, _ = scan(binary, directory.parent.parent/group, s, seed, True)
        expected = {key: [r for r in scanned if (r["arm"], r["index"]) == key]
                    for key in variants("search", index)}
    profiles = []
    bundle = {}
    hits = 0
    for v in variants(group, index):
        entries, hit, profile = trial(binary, directory, s, seed, v, model, choice, require)
        if v in expected and [r[0] for r in entries] != expected[v]:
            raise ValueError(f"{v}: independent replay disagrees with search")
        profiles.append(profile)
        bundle[v] = entries
        hits += int(hit)
    return matched(bundle, profiles), hits


def evaluate(group, binary, root, folder, require=False):
    model, p = prerequisites(), selected()
    plan, directory, info = prepare(binary, root/"audit", group)
    index, expected = 15, {}
    if group == "search":
        ranking, expected = provisional(binary, folder)
        index = ranking["index"]
    elif group == "test":
        from regime_freeze import frozen
        index = frozen(binary, folder)
    record = provenance(group, info, index, folder)
    if group != "pilot":
        publish(directory, "audit.json", encode(record))
    start = monotonic()
    hits = 0
    entries = []
    for i, case in enumerate(plan, 1):
        try:
            rows, fresh = history(binary, directory, *case, group, index, expected.get(case, {}), model, p, require)
        except Exception as error:
            raise RuntimeError(f"History {case}") from error
        entries.extend(rows)
        hits += fresh
        if i == 1 or i % 8 == 0 or i == len(plan):
            print(f"{group} {i}/{len(plan)} | {len(entries)} traces | {hits} cache | {monotonic()-start:.1f}s", flush=True)
    again = prepare(binary, root/"audit", group)
    if (again != (plan, directory, info) or record != provenance(group, info, index, folder)
            or len(entries) != len(plan)*len(CELLS)*len(variants(group, index))):
        raise ValueError("Incomplete matrix or audit inputs changed")
    scores, checks, events = zip(*entries, strict=True)
    error = max(r["error"] for r in checks if r["error"] is not None)
    if group == "pilot":
        print(f"Technical checks only. Max discrepancy {error}")
        return {}
    name = "audit" if group == "search" else "test-audit"
    tables = {name+".csv": table(checks)}
    if group == "test":
        tables.update({"test.csv": table(scores), "test-episodes.csv": table(events)})
    record.update(trials=len(scores), steps=len(scores)*LENGTH, max_error=error,
                  outputs={k: sha(v) for k, v in tables.items()})
    return {**tables, name+".json": encode(record)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=("pilot", "search", "test"))
    parser.add_argument("--binary", type=Path, default=BINARY)
    parser.add_argument("--cache", type=Path, default=WORK)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--cache-only", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.group == "pilot" and args.write:
        parser.error("Probes cannot be published with the study")
    results = evaluate(args.group, args.binary, args.cache, args.output, args.cache_only)
    for name, body in results.items():
        if args.write:
            publish(args.output, name, body)
        if body != (args.output/name).read_bytes():
            raise ValueError(f"Different audit {name}")


if __name__ == "__main__":
    main()
