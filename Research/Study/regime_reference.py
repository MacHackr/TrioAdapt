"""TA-10c. Cross-check published former controllers and rescore all closed feedback arms."""
from __future__ import annotations

import argparse
from dataclasses import asdict, replace
import json
from math import isfinite
import os
from pathlib import Path
import subprocess
from time import monotonic

from analyze import MEAL_PLANS, RESULTS, dataset
from campaign import BUILD, cases, write_atomic
from fork_runner import publish, table
from inference import grouped, load
from metrics import DAY, HOUR, LENGTH, START, parse, score
from prefix import HEADER, TZ, sha
from prefix_series import encode
from regime_check import check_pump, verify_signal
from regime_feedback import OUTPUT as FEEDBACK
from regime_freeze import frozen
from regime_select import SWIFT, selected, prerequisites
from sensor_runner import pack, unpack

HERE = Path(__file__).parent
OUTPUT = RESULTS / "TA10/Reference"
CACHE = BUILD / "regime-reference"
BINARY = CACHE / "trio-study"
PLANS = (*MEAL_PLANS, "settings", "model")
NEW = ("regime", "regimeMemory")
SUBSETS = ("pulseUp", "pulseDown", "briefUp", "briefDown")


def ordered(plan):
    if plan not in PLANS:
        raise ValueError(f"{plan}: unknown series")
    return (("combined", "memory") if plan in MEAL_PLANS else ("combined",)) + NEW


def previous(plan):
    controls = ordered(plan)[:-2]
    former = dataset(plan, controls[0], left=controls[-1])
    return {c: former[c] for c in cases(plan, controls)}


def identity(plan, binary_hash, index):
    inputs = [HERE/name for name in ("REGIME_REFERENCE.md", "regime_reference.py", "regime_check.py",
                                      "metrics.py", "inference.py", "analyze.py", "campaign.py")]
    inputs += [SWIFT/name for name in ("RegimeEvaluation.swift", "Control/RegimeLoop.swift",
                                       "Generated/RegimeChoice.swift", "Generated/RegimeSelection.swift",
                                       "Generated/MealTrees.swift", "Generated/MealSelection.swift",
                                       "Generated/ForecastSelection.swift")]
    inputs += [FEEDBACK/"choice.json"]
    return dict(plan=plan, binary_sha256=binary_hash, response=index, tz=TZ, filter=selected().index,
                inputs={p.name: sha(p.read_bytes()) for p in inputs}, arms=list(ordered(plan)),
                cases_sha256=sha(encode([asdict(c) for c in cases(plan, ordered(plan))])))


def command(binary, c):
    return [binary, "regime-reference", str(c.subject), str(c.seed), c.scenario, c.policy, c.option]


def fetch(binary, root, case, cache_only):
    path = root/(case.key + ".gz")
    if path.is_file():
        return (*unpack(path.read_bytes()), True)
    if cache_only:
        raise FileNotFoundError(path)
    trial = subprocess.run(command(binary, case), capture_output=True, env={**os.environ, "TZ": TZ}, timeout=1800)
    if trial.returncode:
        raise RuntimeError(f"{case.key}: {trial.returncode} " + trial.stderr[-1200:].decode(errors="replace"))
    return trial.stdout, trial.stderr, False


def profiles(doc, plan, case, index):
    levels = doc.pop("profiles")
    if doc != dict(plan=plan, subject=case.subject, seed=case.seed, scenario=case.scenario,
                   policy=case.policy, option=case.option, response=index, filter=31, meal=5, arms=list(ordered(plan))):
        raise ValueError("Mismatched case or response")
    for p, k in zip(levels, range(7, 14), strict=True):
        if (set(p) != {"tenths", "hourly", "sensitivity", "gramsPerUnit", "scale"} or p["tenths"] != k
                or p["scale"] != k/10 or p["hourly"] > 4 or any(not isfinite(x) or x <= 0 for x in p.values())):
            raise ValueError("Invalid synthetic profile")
    return {p["tenths"]: p for p in levels}


def next_edit(sensor, policy, last, tenths):
    baseline, high = {"standard": (4, 25), "strict": (2, 20), "lenient": (6, 30)}[policy]
    values = [g for g in sensor if g is not None]
    n = len(values)
    if n*10 < 9*DAY:
        return "inadequate", tenths
    low = 100*sum(g < 70 for g in values)
    if low > baseline*n or 100*sum(g < 54 for g in values) > n:
        step = -1
    elif low < n and 100*sum(g > 180 for g in values) > high*n:
        step = 1
    else:
        return "stable", tenths
    if last < 2*DAY:
        return "blocked", tenths
    if not 7 <= tenths + step <= 13:
        return "limit", tenths
    return ("up" if step > 0 else "down"), tenths + step


def inspect(case, rows, levels):
    active = None
    age, number = 2*DAY, 10
    on_low, since = 0, 6
    memory = case.arm in ("regimeMemory", "memory")
    changes = 0
    history = []
    for i, r in enumerate(rows):
        review = "none"
        if case.policy != "fixed" and not i % DAY and i > START:
            review, level = next_edit([v["cgm"] for v in rows[i-DAY:i]], case.policy, age, number)
            if level != number:
                age = 0
                number = level
        profile = levels[number]
        if r["review"] != review or r["scale"] != profile["scale"]:
            raise ValueError(f"{i}: different profile review")
        age += 1
        active, smaller = check_pump(r, profile, active, memory)
        changes += int(smaller and i >= START)
        on_low = on_low+1 if r["cgm"] is not None and r["cgm"] < 65 else 0
        rescue = case.option != "noRescue" and on_low >= 2 and since >= 6
        if r["rescue"] != (15 if rescue else 0):
            raise ValueError(f"{i}: unexpected rescue")
        since = 1 if rescue else since + 1
        if rescue:
            on_low = 0
        history.append(profile)
    return history, changes


def recovery(case, raw):
    if case.scenario not in SUBSETS:
        raise ValueError("No complete pulse")
    step = START + (DAY if case.scenario.startswith("pulse") else 6*HOUR)
    n = raw[step:step+DAY]
    if len(n) != DAY:
        raise ValueError("Incomplete post-pulse period")
    result = dict(**asdict(case), start=step, rescues=sum(r["rescue"] > 0 for r in n),
                  edits=sum(r["review"] in ("up", "down") for r in n))
    for label, series in (("sensor", [r["cgm"] for r in n if r["cgm"] is not None]),
                          ("plasma", [r["plasma"] for r in n])):
        if not series:
            raise ValueError("Unobserved post-pulse window")
        result[label+"N"] = len(series)
        result[label+"In"] = sum(70 <= x <= 180 for x in series)
        result[label+"Low"] = sum(x < 70 for x in series)
        result[label+"VeryLow"] = sum(x < 54 for x in series)
    return result


def audit(plan, case, raw, evidence, reference, index, model, choice):
    levels = profiles(json.loads(evidence), plan, case, index)
    parts = raw.split(HEADER)
    if parts[0] or len(parts) != len(ordered(plan))+1 or any(r.count(b"\n") != LENGTH for r in parts[1:]):
        raise ValueError("Incomplete trajectory or changed CSV layout")
    rows, checks, periods = {}, {}, {}
    stimulus = None
    regularchoice = None
    for arm, part in zip(ordered(plan), parts[1:], strict=True):
        trial = replace(case, arm=arm)
        blob = HEADER + part
        row = score(trial, blob)
        if stimulus is None:
            stimulus = row["stimuli"]
        if row["stimuli"] != stimulus:
            raise ValueError("Different coverage or exogenous series")
        trace = parse(blob)
        sequence, changed = inspect(trial, trace, levels)
        if arm in NEW:
            error = verify_signal(trace, sequence, dict(arm="joint", index=index), model, choice)
            if arm == "regime":
                regularchoice = trace
            else:
                for t, (a, b) in enumerate(zip(regularchoice, trace, strict=True)):
                    if a["meal"] != b["meal"]:
                        if not b["meal"] < a["meal"]:
                            raise ValueError("First meal difference was not a reduction")
                        if any(a[k] != b[k] for k in ("plasma", "cgm", "review", "reported", "scale")):
                            raise ValueError("Unmatched data before meal")
                        break
                    if a != b:
                        raise ValueError(f"{t}: divergence before different action")
        else:
            error = None
            if (reference[trial]["sha256"], reference[trial]["stimuli"]) != (row["sha256"], stimulus):
                raise ValueError(f"{trial.key}: different earlier controller")
        rows[trial] = row
        checks[trial] = dict(**asdict(trial), sha256=row["sha256"], stimuli=stimulus, reductions=changed, error=error)
        if case.scenario in SUBSETS:
            periods[trial] = recovery(trial, trace)
    return rows, checks, periods


def evaluate(plan, binary, root, index, require, probe):
    model, choice = prerequisites(), selected()
    info = identity(plan, sha(binary.read_bytes()), index)
    base = previous(plan)
    planned = cases(plan, ("combined",))
    folder = root/plan
    folder.mkdir(parents=True, exist_ok=True)
    if not (folder/"identity.json").is_file() and any(folder.iterdir()):
        raise ValueError("Missing build identity")
    publish(folder, "identity.json", encode(info))
    full, tests, episodes = {}, {}, {}
    start = monotonic()
    hits = 0
    for n, case in enumerate(planned[:1] if probe else planned, 1):
        try:
            raw, proof, cached = fetch(binary, folder, case, require)
            rows, checks, periods = audit(plan, case, raw, proof, base, index, model, choice)
        except Exception as error:
            raise RuntimeError(case.key) from error
        if not cached:
            write_atomic(folder/(case.key + ".gz"), pack(raw, proof))
        full.update(rows)
        tests.update(checks)
        episodes.update(periods)
        hits += int(cached)
        if n == 1 or n % 8 == 0 or n == len(planned):
            print(f"{plan} {n}/{len(planned)} | {len(full)} trajectories | {hits} cache | {monotonic()-start:.1f}s", flush=True)
    if probe:
        return {}
    if info != identity(plan, sha(binary.read_bytes()), index) or previous(plan) != base:
        raise ValueError("Intervention or control inputs changed")
    for arm in ordered(plan)[1:]:
        grouped(plan, full, arm, "combined")
    expected = cases(plan, ordered(plan))
    pulse = [k for k in expected if k.scenario in SUBSETS]
    if set(expected) != set(full) or set(expected) != set(tests) or set(episodes) != set(pulse):
        raise ValueError("Incomplete evidence")
    tables = {plan+".csv": table([full[k] for k in cases(plan, NEW)]),
              plan+"-verification.csv": table([tests[k] for k in expected])}
    if pulse:
        tables[plan+"-recovery.csv"] = table([episodes[k] for k in pulse])
    proof = dict(**info, histories=len(planned), earlier=len(base), trajectories=len(full),
                 signal_error=max(tests[c]["error"] for c in cases(plan, NEW)),
                 outputs={name: sha(data) for name, data in tables.items()})
    return {**tables, plan+".json": encode(proof)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plans", nargs="+", choices=PLANS)
    parser.add_argument("--binary", type=Path, default=BINARY)
    parser.add_argument("--cache", type=Path, default=CACHE)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--cache-only", action="store_true")
    parser.add_argument("--probe", action="store_true")
    args = parser.parse_args()
    if args.probe and args.write:
        parser.error("Cannot publish incomplete observations")
    index = frozen()
    print("Previously selected intervention", index, flush=True)
    for plan in args.plans:
        files = evaluate(plan, args.binary, args.cache, index, args.cache_only, args.probe)
        for name, body in files.items():
            if args.write:
                args.output.mkdir(parents=True, exist_ok=True)
                publish(args.output, name, body)
            if (args.output/name).read_bytes() != body:
                raise ValueError(f"{name}: earlier intervention results differ")
        if not args.probe:
            load(args.output/(plan+".csv"), cases(plan, NEW))


if __name__ == "__main__":
    main()
