"""TA-03 reference campaign after all 40 prechecks. Only whole profiles may enter a checkpoint."""
from __future__ import annotations

import argparse
import gzip
from pathlib import Path

from analyze import dataset
from campaign import BUILD, cases, write_atomic, write_summary
from fork_runner import publish, table
from inference import load
from metrics import LENGTH
from prefix import WIDTH, batch, sha
from prefix_controls import signature
from prefix_series import encode, measure, prepare, profiles, run
from transfer_direct import FOLLOWUP, controls
from transfer_prefix import OUTPUT, REVISION, approved

NAME = "transfer-trio"


def blocks():
    groups = [batch("trio", subject, seed) for subject in range(101, 109) for seed in (8101, 8102)]
    if [case for group in groups for case in group] != cases("transfer", ["trio"]):
        raise ValueError("Unexpected TA-03 design")
    return groups


def additional_controls(root, traces):
    direct = controls(root, followup=True)
    records = []
    for case, raw in zip(FOLLOWUP, direct, strict=True):
        candidate = gzip.decompress((traces / (case.key + ".csv.gz")).read_bytes())
        if candidate != raw:
            raise ValueError(f"{case.key}: difference in additional single-run control")
        records.append(dict(case=case.key, sha256=sha(raw), bytes_compared=len(raw)))
    return records


def consecutive(planned, files, finish):
    complete = [group for _, profile in profiles(planned, files) for group in profile]
    if not complete or (finish and complete != planned):
        raise ValueError("Only complete profiles in order. Final release requires all 160 cases")
    return complete


def checkpoint(root, files, peers, output, finish, key, checks):
    groups = blocks()
    complete = consecutive(groups, files, finish)
    final, interim = output/(NAME+".csv"), output/(NAME+".partial.csv")
    if final.exists() and not finish:
        raise ValueError("Cannot replace the completed series")
    results, details = [], []
    for group in complete:
        rows, summary, _ = measure(group, files, peers, True)
        results += rows
        details.append(summary)
    if signature(files[0]) != key:
        raise ValueError("Executable changed in this transfer cache")
    checked = files[0].parent / (NAME + ".rescored.csv")
    write_summary(checked, results)
    load(checked, [case for group in complete for case in group])
    data = checked.read_bytes()
    if data != table(results) or (interim.exists() and not data.startswith(interim.read_bytes())):
        raise ValueError("The reference series disagrees with a previously published checkpoint")
    if finish:
        spot = additional_controls(root, files[1])
        used = sum(c["calls"] for c in details)
        saved = sum(c["saved"] for c in details)
        if used + saved != WIDTH * LENGTH * len(groups):
            raise ValueError("Incomplete history reconstruction")
        report = dict(revision=REVISION, binary_sha256=key, controls_sha256=checks,
                      measurements_sha256=sha(data), batches=details, followup=spot,
                      total=used + saved, calls=used, saved=saved,
                      series_sha256=signature(Path(__file__)))
        if final.exists() and final.read_bytes() != data:
            raise ValueError("Previously completed reference series has changed")
        publish(output, NAME+"-history.json", encode(report))
    write_atomic(interim, data)
    if finish:
        interim.replace(final)
    print(f"{NAME} | {len(results)}/160 | {'final' if finish else 'partial'} | {sha(data)}", flush=True)


def setup(root, key, checks):
    work = root / "transfer-reference"
    audit = work / "series.json"
    if work.is_dir() and not audit.exists() and any(work.iterdir()):
        raise ValueError("Cache lacks its TA-03 receipt")
    work.mkdir(parents=True, exist_ok=True)
    record = dict(revision=REVISION, binary_sha256=key, controls_sha256=checks,
                  series_sha256=signature(Path(__file__)))
    publish(work, audit.name, encode(record))
    return prepare(work, root / "transfer-prefix", "transfer", blocks(), key, checks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run", "check", "finish"))
    parser.add_argument("--root", type=Path, default=BUILD)
    parser.add_argument("--jobs", type=int, default=1, choices=range(1, 5))
    parser.add_argument("--subjects", nargs="+", type=int, choices=range(101, 109))
    args = parser.parse_args()
    if args.subjects and args.action != "run":
        parser.error("Publish the complete ordered design only")
    key, checks = approved(args.root)
    files = setup(args.root, key, checks)
    peers = dataset("transfer", "ablation")
    if args.action == "run":
        groups = [g for g in blocks() if not args.subjects or g[0].subject in args.subjects]
        run(groups, files, peers, args.jobs)
    else:
        checkpoint(args.root, files, peers, OUTPUT, args.action == "finish", key, checks)
    if files != setup(args.root, key, checks):
        raise ValueError("Inputs changed during TA-03 collection")


if __name__ == "__main__":
    main()
