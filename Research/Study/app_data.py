"""Project verified synthetic reference runs for read-only display in the iPhone app."""
import argparse
import csv
import gzip
import json
from pathlib import Path
from statistics import median

from campaign import ROOT, BUILD, cases, write_atomic
from metrics import DAY, START, Case, parse, score

REVISION = "40664087d1d816cb9a429cbafd20d9551df3af57"
DESTINATION = ROOT / "Trio/Resources/TrioAdapt"
STUDY = ROOT / "Research/Results/TA01"


def csv_index(path, arm):
    with path.open() as stream:
        return {Case(r["arm"], int(r["subject"]), int(r["seed"]), r["scenario"], r["policy"], r["option"]): r
                for r in csv.DictReader(stream) if r["arm"] == arm}


def project(data, case, expected_tape, expected_hash=None):
    if case.arm != "trio" or case.option != "nominal":
        raise ValueError("Only synthetic TA-01 reference cases are allowed")
    summary = score(case, data)
    if summary["stimuli"] != expected_tape or (expected_hash and summary["sha256"] != expected_hash):
        raise ValueError(f"{case.key}: source digest mismatch")
    rows = parse(data)
    assessed = rows[START:]
    output = {
        "sha256": summary["sha256"],
        "cgm": [r["cgm"] for r in assessed],
        "factors": [r["factor"] for r in assessed],
        "preFactor": median(r["factor"] for r in rows[START - DAY:START]),
        "edits": [i for i, r in enumerate(assessed) if r["review"] in ("up", "down")],
        "rescueCount": sum(r["rescue"] > 0 for r in assessed),
    }
    if summary["edits"] != len(output["edits"]) or summary["rescues"] != output["rescueCount"]:
        raise ValueError("Projection failed to preserve review information")
    return output


def archive(folder, subject, seed, adapt, trio):
    group = {"revision": REVISION, "subject": subject, "seed": seed, "cases": {}}
    for case in cases("primary", ["trio"]):
        if (case.subject, case.seed) != (subject, seed):
            continue
        counterpart = Case("adapt", subject, seed, case.scenario, case.policy)
        data = gzip.decompress((folder / "traces" / (case.key + ".csv.gz")).read_bytes())
        group["cases"][case.scenario + "-" + case.policy] = project(
            data, case, adapt[counterpart]["stimuli"], trio[case]["sha256"] if trio else None
        )
    if len(group["cases"]) != 10:
        raise ValueError("A reference pack needs all ten primary cases for this virtual profile and seed")
    return (json.dumps(group, allow_nan=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=BUILD / "confirm")
    parser.add_argument("--destination", type=Path, default=DESTINATION)
    parser.add_argument("--subject", type=int, choices=range(3, 11))
    parser.add_argument("--seed", type=int, choices=range(4101, 4105))
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    adapt = csv_index(STUDY / "primary-adapt-ablation.csv", "adapt")
    final = STUDY / "primary-trio.csv"
    trio = csv_index(final, "trio") if final.exists() else None
    if not trio and not (args.subject and args.seed):
        parser.error("Bulk export requires the completed reference summary.")
    if args.write:
        args.destination.mkdir(parents=True, exist_ok=True)
    for subject in [args.subject] if args.subject else range(3, 11):
        for seed in [args.seed] if args.seed else range(4101, 4105):
            out = args.destination / f"TA01-{subject}-{seed}.json"
            data = archive(args.cache, subject, seed, adapt, trio)
            if args.write:
                write_atomic(out, data)
            if data != out.read_bytes():
                raise SystemExit(f"{out.name} differs from source data")
            print(f"{out.name} verified, 10 synthetic readouts.")


if __name__ == "__main__":
    main()
