"""TA-18. Compare measured review burdens with a common, lossless deadline on each side."""
from __future__ import annotations

import argparse

from certainty_measure import DEST, measurements
from certainty_tables import by_arm, compare
from fork_runner import publish, table
from paired_runner import STAGES
from prefix import sha
from prefix_controls import signature
from prefix_series import encode
from schedule_cases import HERE, PLANS


def analyze(plan, stage, write=False, output=DEST/"Analysis"):
    candidates, original = measurements(plan, "controllers")
    receipts = {"controllers": original}
    data = current = candidates
    if stage != "controllers":
        current, receipts[stage] = measurements(plan, stage)
        if current.keys() & candidates.keys():
            raise ValueError("Duplicated daily input")
        data = {**candidates, **current}
    lead, times = by_arm(plan, current)
    groups, pairs = compare(plan, stage, data)
    stem = f"{plan}-{stage}"
    tables = {"deadlines": lead, "times": times, "comparisons": groups, "pairs": pairs}
    sizes = {name: len(items) for name, items in tables.items()}
    files = {f"{stem}-{name}.csv": table(items) for name, items in tables.items()}
    sources = ("certainty_analysis.py", "certainty_tables.py", "schedule_cases.py")
    files[stem+".json"] = encode(dict(plan=plan, stage=stage, measurements=receipts, counts=sizes,
                                      inputs={name: signature(HERE/name) for name in sources},
                                      outputs={k: sha(v) for k, v in files.items()}))
    if write:
        output.mkdir(parents=True, exist_ok=True)
    for name, blob in files.items():
        if write:
            publish(output, name, blob)
        if (output/name).read_bytes() != blob:
            raise ValueError(f"{name} differs from the verified result")
    print(stem, sizes, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plans", nargs="+", choices=PLANS)
    parser.add_argument("--stage", choices=STAGES, default="controllers")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for plan in args.plans:
        analyze(plan, args.stage, args.write)


if __name__ == "__main__":
    main()
