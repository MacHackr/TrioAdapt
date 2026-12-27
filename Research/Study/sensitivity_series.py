"""Run or publish complete TA-01 supplement groups after the direct history checks."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict
from pathlib import Path
from time import monotonic

from campaign import BUILD, write_atomic
from fork_runner import publish, table
from inference import load
from metrics import LENGTH
from prefix import sha
from prefix_controls import signature
from prefix_series import encode
from sensitivity_batch import OUTPUT, compare, measure, paths, precheck
from sensitivity_direct import PLANS, WIDTH, controls, groups


def complete(planned, work):
    result = []
    for i in range(0, len(planned), 2):
        pair = planned[i:i+2]
        if len(pair) != 2 or pair[0][0].subject != pair[1][0].subject:
            raise ValueError("Both stimuli of the same subject are required")
        if not all(paths(work, cell)[0].is_file() for cell in pair):
            break
        result.extend(pair)
    return result


def setup(root, plan):
    program, work, peers, proof = precheck(root, plan)
    planned = groups(plan)
    source = dict(controls_sha256=proof, groups=[[asdict(c) for c in cell] for cell in planned],
                  source_sha256=signature(work/"source.json"), executable_sha256=signature(program),
                  runner_sha256=signature(Path(__file__)))
    publish(work, "series.json", encode(source))
    return planned, program, work, peers, source


def run(plan, planned, program, work, peers, jobs, subjects=None):
    if subjects:
        if len(set(subjects)) != len(subjects):
            raise ValueError("Repeated profiles")
        planned = [cell for cell in planned if cell[0].subject in subjects]
    if not planned or len({paths(work, cell)[0] for cell in planned}) != len(planned):
        raise ValueError("Expected distinct groups")
    start = monotonic()
    key = signature(program)
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        pending = {pool.submit(measure, plan, cell, program, work, peers, False): cell for cell in planned}
        for i, future in enumerate(as_completed(pending), 1):
            cell = pending[future]
            _, summary, hit = future.result()
            if key != signature(program):
                raise ValueError("Program changed during sensitivity series")
            print(f"{plan} {i}/{len(pending)} {monotonic()-start:.1f}s {cell[0].subject}/{cell[0].seed}",
                  f'{summary["calls"]} calls', "cache" if hit else "computed", flush=True)


def checkpoint(root, plan, planned, program, work, peers, source, finish):
    found = complete(planned, work)
    if not found or (finish and found != planned):
        raise ValueError("Only complete profiles in order; a final result requires all eight")
    tag = plan+"-trio"
    final, interim = OUTPUT/(tag+".csv"), OUTPUT/(tag+".partial.csv")
    if final.exists() and not finish:
        raise ValueError("The complete reference has already been published")
    results, details = [], []
    for cell in found:
        rows, summary, _ = measure(plan, cell, program, work, peers)
        results += rows
        details.append(summary)
    if signature(program) != source["executable_sha256"] or signature(Path(__file__)) != source["runner_sha256"]:
        raise ValueError("Program changed before publication")
    verified = work/(tag+".verified.csv")
    data = table(results)
    write_atomic(verified, data)
    load(verified, [case for cell in found for case in cell])
    if interim.exists() and not data.startswith(interim.read_bytes()):
        raise ValueError("Changed source or loss of earlier results")
    if finish:
        direct, late = controls(root, plan, late=True)
        checks = compare(work, direct)
        used, saved = (sum(x[k] for x in details) for k in ("calls", "saved"))
        if used+saved != WIDTH[plan]*LENGTH*len(planned):
            raise ValueError("Incomplete history reconstruction")
        report = dict(plan=plan, controls_sha256=source["controls_sha256"], binary_sha256=signature(program),
                      measurements_sha256=sha(data), batches=details, followup=checks, single_sha256=late,
                      total=used+saved, calls=used, saved=saved, series_sha256=sha(encode(source)),
                      runner_sha256=signature(Path(__file__)))
        if final.exists() and final.read_bytes() != data:
            raise ValueError("Previously completed reference changed")
        publish(OUTPUT, tag+"-history.json", encode(report))
    write_atomic(interim, data)
    if finish:
        interim.replace(final)
    print(f"{tag} | {len(results)}/{len(peers)} | {'final' if finish else 'partial'} | {sha(data)}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=PLANS)
    parser.add_argument("action", choices=("run", "check", "finish"))
    parser.add_argument("--root", type=Path, default=BUILD)
    parser.add_argument("--jobs", type=int, default=1, choices=range(1, 7))
    parser.add_argument("--subjects", nargs="+", type=int, choices=range(3, 11))
    args = parser.parse_args()
    if args.action != "run" and (args.subjects or args.jobs != 1):
        parser.error("Publishing uses the complete consecutive portfolio")
    planned, program, work, peers, source = setup(args.root, args.plan)
    if args.action == "run":
        run(args.plan, planned, program, work, peers, args.jobs, args.subjects)
    else:
        checkpoint(args.root, args.plan, planned, program, work, peers, source, args.action == "finish")
    if (planned, program, work, peers, source) != setup(args.root, args.plan):
        raise ValueError("Control or program changed during the sensitivity series")


if __name__ == "__main__":
    main()
