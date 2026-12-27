"""TA-25c. Require exact controls from an isolated build before any new counterfactual runs."""
from __future__ import annotations

import argparse
import gzip
import json
import os
from pathlib import Path
import subprocess as sp
from time import monotonic

from analyze import RESULTS
from campaign import write_atomic
from exposure import source
from metrics import Case
from original_replay import matrix, records, verify
from review_bounds import GRID, STANDARD, Rule
from rule_build import DEFAULT, ROOT, digest, verified
from stable_bounds import require

ORIGINAL = ROOT/"Research/.build/confirm/traces"
CONTROLS = (Case("adapt", 10, 4101, "up", "standard"), Case("trio", 9, 4102, "up", "standard"))
SPOT = Rule(13, 4, 72, 3)


def sources():
    trials, inputs = {}, {}
    for spec in (source("primary"), matrix("primary", "trio")):
        path, design = spec
        full, fingerprint = records(RESULTS / path, design)
        inputs[path.as_posix()] = fingerprint
        for record in full:
            if record.case.arm in ("trio", "adapt"):
                trials[record.case] = record
    require(len(trials) == 640, "Incomplete original inputs")
    return trials, inputs


def raw(folder, case):
    path = folder / (case.key + ".csv.gz")
    require(path.is_file() and not path.is_symlink(), "Missing or nonlocal original")
    return gzip.decompress(path.read_bytes())


def execute(program, case, rule):
    require(rule in GRID and case.policy == "standard", "Only the daily grid is available")
    start = monotonic()
    run = sp.run([program, *case.arguments], timeout=7200, check=True, capture_output=True,
                 env=dict(os.environ, TZ="Europe/Berlin", TA25C_RULE=rule.key))
    print(f"{case.key} {rule.key} {monotonic()-start:.1f}s", flush=True)
    return run.stdout


def compressed(blob):
    return gzip.compress(blob, compresslevel=6, mtime=0)


def certificate(folder, run=False, original=ORIGINAL):
    target, build = verified(folder)
    trials, inputs = sources()
    checks = []
    cache = folder/"controls"
    if run:
        cache.mkdir(exist_ok=True)
    for case in CONTROLS:
        expected = trials[case]
        historical = raw(original, case)
        verify(expected, historical)
        archive = cache/(case.key+".csv.gz")
        if run and not archive.exists():
            result = execute(target, case, STANDARD)
            verify(expected, result)
            require(result == historical, "Control export changed")
            write_atomic(archive, compressed(result))
        result = raw(cache, case)
        require(verify(expected, result) == digest(historical) and result == historical, "Not a direct match")
        checks.append(dict(case=case.key, sha256=digest(result), bytes=len(result)))
    payload = dict(build=build, checks=checks, inputs=inputs, rule=STANDARD.key)
    proof = cache/"controls.json"
    if run and not proof.exists():
        write_atomic(proof, (json.dumps(payload, sort_keys=True, indent=2)+"\n").encode())
    require(json.loads(proof.read_bytes()) == payload, "Control receipt does not match this build")
    return target, trials, payload


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder", type=Path, default=DEFAULT)
    parser.add_argument("--original", type=Path, default=ORIGINAL)
    parser.add_argument("--run", action="store_true")
    args = parser.parse_args()
    _, _, facts = certificate(args.folder.resolve(), args.run, args.original.resolve())
    print("Both complete original controls match byte for byte.", facts["checks"])


if __name__ == "__main__":
    main()
