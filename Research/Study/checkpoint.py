"""Rescore completed profile blocks, then verify a full export against every saved checkpoint."""
from __future__ import annotations

import argparse
from dataclasses import asdict, replace
import gzip
import hashlib
from itertools import groupby
import json
from pathlib import Path

from analyze import RESULTS, dataset
from campaign import cases, write_atomic, write_summary
from inference import load
from metrics import Case, score

BINARIES = {
    "TA01": "8653b1136eb6d8e9b0a83db2b29af9f2c62b1903c94e3502f82aba2dc50664ad",
    "TA02": "55880fd08abe563671c96da880f467df3b30e08aa8d82c3a1948d1b616f86da9",
    "TA03": "767a5ffee6a3172f3486dceb428e219dfcb32a6fb5f8bea10276065bbd36b007",
}


def complete_blocks(planned: list[Case], root: Path):
    # A running worker commits a trace atomically. Ignore its temporary .part file.
    for _, group in groupby(planned, key=lambda x: x.subject):
        block = list(group)
        if not all((root / (case.key + ".csv.gz")).is_file() for case in block):
            break
        yield from block


def verified(work: Path, plan: str, arm: str, study: str):
    manifest = json.loads((work / f"{plan}-{arm}.json").read_bytes())
    digest = hashlib.sha256((work / "trio-study").read_bytes()).hexdigest()
    if digest != BINARIES[study] or digest != manifest["binary_sha256"]:
        raise ValueError("Cache does not use the historical study binary")
    planned = cases(plan, [arm])
    if manifest["cases"] != [asdict(c) for c in planned] or manifest["plan"] != plan or manifest["tz"] != "Europe/Berlin":
        raise ValueError("Manifest differs from the declared plan")
    return planned


def publish(work: Path, plan: str, arm: str, finish: bool):
    study = "TA02" if arm != "trio" else "TA03" if plan == "transfer" else "TA01"
    if study == "TA02" and plan != "primary":
        raise ValueError("TA-02 covers only the primary matrix")
    planned = verified(work, plan, arm, study)
    prefix = list(complete_blocks(planned, work / "traces"))
    if not prefix or (finish and prefix != planned):
        raise ValueError(f"Only {len(prefix)} of {len(planned)} cases in consecutive complete profile blocks")
    destination = RESULTS / study
    destination.mkdir(parents=True, exist_ok=True)
    label = f"{plan}-{arm}"
    final = destination / (label + ".csv")
    partial = destination / (label + ".partial.csv")
    if final.exists() and not finish:
        raise ValueError("An interim checkpoint cannot replace a finished series")
    peers = dataset(plan, "ablation")
    rows = []
    for case in prefix:
        data = gzip.decompress((work / "traces" / (case.key + ".csv.gz")).read_bytes())
        row = score(case, data)
        for peer in ("adapt", "ablation"):
            if row["stimuli"] != peers[replace(case, arm=peer)]["stimuli"]:
                raise ValueError(f"Unpaired exposure in {case.key}")
        rows.append(row)
    checked = work / (label + ".rescored.csv")
    write_summary(checked, rows)
    load(checked, prefix)
    data = checked.read_bytes()
    if partial.exists() and not data.startswith(partial.read_bytes()):
        raise ValueError("A previous checkpoint is no longer an exact prefix")
    if finish:
        if json.loads((work / (label + "-failures.json")).read_bytes()) or data != (work / final.name).read_bytes():
            raise ValueError("Final campaign output differs from independently rescored traces")
        if final.exists() and final.read_bytes() != data:
            raise ValueError("Existing final data differ")
        # Replace only the progress file managed by this command, after verifying all bytes.
        write_atomic(partial, data)
        partial.replace(final)
    else:
        write_atomic(partial, data)
    print(f"{label} | {len(prefix)}/{len(planned)} | {'final' if finish else 'partial'} | {hashlib.sha256(data).hexdigest()}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=("primary", "stress", "settings", "model", "transfer"))
    parser.add_argument("arm", choices=("trio", "logarithmic", "sigmoid"))
    parser.add_argument("cache", type=Path)
    parser.add_argument("--finish", action="store_true", help="Require a complete success manifest and matching final CSV")
    args = parser.parse_args()
    publish(args.cache, args.plan, args.arm, args.finish)


if __name__ == "__main__":
    main()
