"""Generate and verify TA-15 tables without new simulations or any partial reference series."""
from __future__ import annotations

import argparse
from pathlib import Path

from fork_runner import publish, table
from joint_cases import require
from joint_tables import GROUPS, load_matrix, tables
from joint_verify import audit
from paired_runner import PLANS, STAGES
from prefix import sha
from prefix_controls import signature
from prefix_series import encode
from schedule_cases import HERE, RESULTS

FILES = ("JOINT_CASES.md", "joint_analysis.py", "joint_cases.py", "joint_tables.py", "joint_verify.py",
         "metrics.py", "inference.py", "campaign.py", "analyze.py", "schedule_cases.py",
         "paired_contrasts.py", "paired_runner.py", "necessity.py", "offset_runner.py")
OUTPUT = RESULTS / "TA15/Analysis"


def source_signature(loaded):
    units, data, pairs = loaded
    return dict(units=len(units), profiles=len({i for i, _ in units}), comparisons=pairs, histories=len(data),
                scored_sha256=sha(encode({case.key:row for case,row in data.items()})),
                inputs={name:signature(HERE/name) for name in FILES})


def generate(plan, stage):
    loaded = load_matrix(plan, stage)
    before = source_signature(loaded)
    values = tables(plan, *loaded)
    audit(plan, *loaded, values)
    require(before == source_signature(loaded), "Input data changed during execution")
    name = plan+"-"+stage
    files = {f"{name}-{key}.csv":table(values[key]) for key in GROUPS}
    proof = dict(plan=plan, stage=stage, **before, rows={k:len(v) for k,v in values.items()},
                 outputs={k:sha(v) for k,v in files.items()})
    files[name+".json"] = encode(proof)
    return proof, files


def store(folder, files, write):
    for name, blob in files.items():
        path = folder / name
        if path.exists():
            require(path.read_bytes() == blob, f"Different earlier output {name}")
        elif not write:
            raise ValueError(f"Missing output {name}")
    if write:
        folder.mkdir(parents=True, exist_ok=True)
        for name, blob in files.items():
            publish(folder, name, blob)
    for name, blob in files.items():
        require((folder/name).read_bytes() == blob, f"Unverified output {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plans", nargs="+", choices=PLANS)
    parser.add_argument("--stage", choices=STAGES, default="controllers")
    parser.add_argument("--output", type=Path, default=OUTPUT)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    require(len(set(args.plans)) == len(args.plans), "Duplicate plan")
    if args.stage == "dynamic":
        require(args.plans == ["primary"], "Dynamic references exist only in the primary group")
    for plan in args.plans:
        proof, files = generate(plan, args.stage)
        store(args.output, files, args.write)
        totals = proof["rows"]
        print(f"{plan}/{args.stage} | {proof['profiles']} profiles | {proof['units']} units | "
              f"{totals['cases']} complete cases across {len(proof['comparisons'])} comparisons verified", flush=True)


if __name__ == "__main__":
    main()
