"""Reproduce the TA-13 complete matched group summaries without reading the raw trace cache."""
from __future__ import annotations

import argparse
from pathlib import Path

from fork_runner import publish, table
from inference import RANDOM_STATE, REPLICATES
from paired_contrasts import compare, comparisons
from paired_evidence import evidence, require
from paired_runner import DEST, PLANS, STAGES, methods
from paired_tables import describe
from prefix import sha
from prefix_controls import signature
from prefix_series import encode
from schedule_cases import HERE

REPORTS = DEST/"Analysis"
SCRIPTS = ("PAIRED_TIME.md", "paired_analysis.py", "paired_tables.py", "paired_contrasts.py",
           "paired_evidence.py", "paired_runner.py", "paired_time.py", "paired_trace.py",
           "inference.py", "schedule_cases.py", "metrics.py")


def gather(plan, stage, source):
    active = methods(plan, stage)
    steps = ["controllers"] if stage == "controllers" else ["controllers", stage]
    worlds, proofs = {}, {}
    for step in steps:
        data, digest = evidence(plan, step, source)
        require(not worlds.keys() & data.keys())
        worlds.update(data)
        proofs[step] = digest
    subset = {c:g for c,g in worlds.items() if c.arm in active}
    require({c.arm for c in subset} == set(active))
    return worlds, subset, proofs


def generate(plan, stage, source=DEST/"Measurements"):
    inputs = {k:signature(HERE/k) for k in SCRIPTS}
    worlds, subset, proofs = gather(plan, stage, source)
    results = {**describe(plan, subset), **compare(plan, stage, worlds)}
    for rows in results.values():
        require(rows and all(rows[0].keys() == row.keys() for row in rows))
    stem = plan+"-"+stage
    files = {f"{stem}-{k}.csv":table(rows) for k, rows in results.items()}
    require(inputs == {k:signature(HERE/k) for k in SCRIPTS})
    require(proofs == {k:signature(source/(plan+"-"+k+".json")) for k in proofs})
    info = dict(plan=plan, stage=stage, arms=list(methods(plan, stage)), measurements=proofs,
                arm_pairs=comparisons(plan, stage), inputs=inputs,
                bootstrap=dict(generator="numpy PCG64", seed=RANDOM_STATE, n=REPLICATES,
                               unit="subject", limits=[0.025,0.975], interpolation="linear"),
                rows={k:len(rows) for k, rows in results.items()},
                outputs={name:sha(content) for name,content in files.items()})
    return {**files, stem+".json":encode(info)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plans", nargs="+", choices=PLANS)
    parser.add_argument("--stage", choices=STAGES, default="controllers")
    parser.add_argument("--source", type=Path, default=DEST/"Measurements")
    parser.add_argument("--output", type=Path, default=REPORTS)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for plan in args.plans:
        files = generate(plan, args.stage, args.source)
        if args.write:
            args.output.mkdir(parents=True, exist_ok=True)
        for name, blob in files.items():
            if args.write:
                publish(args.output, name, blob)
            if (args.output/name).read_bytes() != blob:
                raise ValueError(f"{name} differs from calculated TA-13 tables")
        print(f"{plan}/{args.stage}: {len(files)-1} complete tables and associated inputs verified", flush=True)


if __name__ == "__main__":
    main()
