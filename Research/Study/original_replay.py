"""Read-only, direct replication of a recorded Trio case, independent of the historical batch executables."""
from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
import gzip
from hashlib import sha256
import io
import os
from pathlib import Path
import subprocess
from time import monotonic

from analyze import RESULTS
from campaign import cases
from inference import load
from metrics import Case, LENGTH, score

# Names on the command line never enter the executable's argument list directly.
# Only complete, validated study matrices can supply direct case arguments.
FOLDERS = {
    "pilot": "Pilot",
    "primary": "TA01",
    "stress": "TA01",
    "settings": "TA01",
    "model": "TA01",
    "transfer": "TA03",
    "validation": "TA04",
    "cadence": "TA05",
    "coordination": "TA07",
    "offset": "TA11",
}
DYNAMIC = ("logarithmic", "sigmoid")


@dataclass(frozen=True)
class Record:
    case: Case
    fields: dict[str, str]


def matrix(plan, arm):
    if plan not in FOLDERS:
        raise ValueError(f"Unknown plan {plan!r}")
    if arm == "trio":
        folder = FOLDERS[plan]
    elif plan == "primary" and arm in DYNAMIC:
        folder = "TA02"
    else:
        raise ValueError(f"No recorded direct reference for {plan}/{arm}")
    name = "reference.csv" if plan == "pilot" else f"{plan}-{arm}.csv"
    return Path(folder) / name, cases(plan, [arm])


def records(path: Path, planned: list[Case]):
    if path.name.endswith(".partial.csv") or not path.is_file():
        raise ValueError(f"Complete table required: {path.name}")
    original = path.read_bytes()
    checked = load(path, planned)
    if list(checked) != planned:
        raise ValueError(f"{path.name}: row sequence differs from the declared design")
    rows = csv.DictReader(io.StringIO(original.decode("utf-8"), newline=""))
    result = [Record(case, row) for case, row in zip(planned, rows, strict=True)]
    if not result or path.read_bytes() != original:
        raise ValueError("Empty or changing case table")
    return result, sha256(original).hexdigest()


def select(full, *, index=None, subject=None, all_cases=False):
    if sum((index is not None, subject is not None, all_cases)) != 1:
        raise ValueError("Choose exactly one extent")
    if all_cases:
        return full
    if index is not None:
        if not 1 <= index <= len(full):
            raise ValueError(f"Index is one-based and at most {len(full)}")
        return [full[index - 1]]
    subset = [r for r in full if r.case.subject == subject]
    if not subset:
        raise ValueError("Unknown virtual profile for this matrix")
    return subset


def verify(record: Record, data: bytes):
    """Match the full uncompressed export first, then rescore all fields without rounding."""
    expected = record.fields
    digest = sha256(data).hexdigest()
    if digest != expected["sha256"]:
        raise ValueError(f"{record.case.key}: raw trace {digest} differs from {expected['sha256']}")
    actual = score(record.case, data)
    if list(actual) != list(expected):
        raise ValueError(f"{record.case.key}: different field order or schema")
    differences = [k for k, v in actual.items() if ("" if v is None else str(v)) != expected[k]]
    if differences:
        raise ValueError(f"{record.case.key}: differing fields {', '.join(differences)}")
    return digest


def read_trace(folder: Path, case: Case):
    path = folder / (case.key + ".csv.gz")
    with gzip.open(path, "rb") as stream:
        return stream.read()


def simulate(binary: Path, case: Case):
    # This is deliberately the individual entry point, including for previously grouped jobs.
    result = subprocess.run([binary, *case.arguments], env={**os.environ, "TZ": "Europe/Berlin"},
                            capture_output=True, timeout=14400, check=True)
    return result.stdout


def run(plan, arm, *, index=None, subject=None, all_cases=False, binary=None, traces=None, root=RESULTS):
    if (binary is None) == (traces is None):
        raise ValueError("Choose one executable or one existing trace folder")
    if binary is not None:
        binary = binary.resolve(strict=True)
    table, planned = matrix(plan, arm)
    path = root / table
    full, digest = records(path, planned)
    selected = select(full, index=index, subject=subject, all_cases=all_cases)
    identity = sha256(binary.read_bytes()).hexdigest() if binary is not None else None
    mode = "direct binary " + identity if identity else "stored traces only"
    print(f"{table} | {digest} | {len(selected)}/{len(full)} | {mode}", flush=True)
    start = monotonic()
    for i, record in enumerate(selected, 1):
        case = record.case
        data = simulate(binary, case) if binary is not None else read_trace(traces, case)
        actual = verify(record, data)
        print(f"{i}/{len(selected)} {case.key} {actual} {monotonic() - start:.1f}s", flush=True)
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError("Case table changed during verification")
    if binary is not None and sha256(binary.read_bytes()).hexdigest() != identity:
        raise ValueError("Executable changed during verification")
    print(f"Matched {len(selected) * LENGTH} steps and {len(selected)} complete case summaries.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=FOLDERS)
    parser.add_argument("--arm", choices=("trio", *DYNAMIC), default="trio")
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--binary", type=Path, help="Recompute each selected trace via one direct invocation")
    source.add_argument("--traces", type=Path, help="Only audit existing .csv.gz files without executing a controller")
    extent = parser.add_mutually_exclusive_group(required=True)
    extent.add_argument("--all", action="store_true", dest="all_cases")
    extent.add_argument("--index", type=int, help="One-based in the published design")
    extent.add_argument("--subject", type=int, help="All planned trials for a virtual profile")
    run(**vars(parser.parse_args()))


if __name__ == "__main__":
    main()
