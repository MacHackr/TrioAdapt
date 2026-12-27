"""TA-19 profile audit from repository files. No raw-data cache or Swift executable required."""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import tempfile

from profile_audit import audit
from profile_records import GROUPS, HERE, RESULTS, STAGES, contrasts, digest, load
from profile_space import exhaustive

BOUND = ("PROFILE_WEIGHTS.md", "profile_sensitivity.py", "profile_records.py", "profile_space.py", "profile_audit.py")
OUT = RESULTS/"TA19"


def serialize(items):
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=list(items[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(items)
    return output.getvalue().encode()


def calculate(plan, stage, root=RESULTS):
    code = {name: digest(HERE/name) for name in BOUND}
    data, inputs = load(plan, stage, root)
    groups = contrasts(plan, stage)
    output = defaultdict(list)
    for arm, against in groups:
        world, measured = audit(plan, stage, data, arm, against, root)
        if inputs.keys() & measured.keys():
            raise ValueError("Duplicate comparison table")
        inputs.update(measured)
        for k, entries in world.items():
            output[k].extend(entries)
    stem = plan+"-"+stage
    files = {f"{stem}-{k}.csv": serialize(items) for k, items in output.items()}
    if inputs != {name: digest(root/name) for name in inputs} or code != {name: digest(HERE/name) for name in code}:
        raise ValueError("The study inputs changed during verification")
    record = dict(plan=plan, stage=stage, comparisons=len(groups), conditions=14*len(groups),
                  ordered=exhaustive().draws, unique=len(exhaustive().weights),
                  inputs=inputs, programs=code, outputs={k: sha256(v).hexdigest() for k, v in files.items()})
    files[stem+".json"] = (json.dumps(record, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()
    return files


def confirm(path, blob, write):
    if write and not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
            source = Path(tmp)/"new"
            source.write_bytes(blob)
            path.hardlink_to(source)
    if path.is_symlink() or not path.is_file() or path.read_bytes() != blob:
        raise ValueError(f"{path} differs from the recomputed result")


def run(plan, stage, write=False, output=OUT):
    files = calculate(plan, stage)
    for name, blob in files.items():
        confirm(output/name, blob, write)
    print(f"{plan}-{stage} · {len(contrasts(plan, stage))} reports, 14 paired criteria per report", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plans", nargs="+", choices=GROUPS)
    parser.add_argument("--stage", choices=STAGES, default="controllers")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for plan in args.plans:
        run(plan, args.stage, args.write)


if __name__ == "__main__":
    main()
