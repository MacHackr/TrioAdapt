"""TA-25c. Produce compact, hash-bound day evidence from the original 640 full exports."""
from __future__ import annotations

import argparse
from dataclasses import replace
import gzip
import json
from pathlib import Path

from campaign import write_atomic
from rule_build import DEFAULT
from rule_controls import ORIGINAL, compressed, raw, sources
from rule_evidence import equivalent, read_original
from stable_bounds import require


def encode(data):
    return compressed(json.dumps(data, sort_keys=True, separators=(",", ":"), allow_nan=False).encode())


def originals(original, work, write=False):
    trials, inputs = sources()
    proof = dict(inputs=inputs, cases={})
    part = work/"verified-days"
    part.mkdir(exist_ok=True, parents=True)
    for case, record in trials.items():
        if case.policy != "standard":
            continue
        fixed = replace(case, policy="fixed")
        items = []
        for c in (case, fixed):
            filename = part/(c.key+".json")
            record = trials[c]
            if write and not filename.exists():
                item = read_original(record, raw=raw(original, c))
                info = dict(sha256=item.row["sha256"], blocks=list(item.blocks))
                write_atomic(filename, json.dumps(info, sort_keys=True).encode())
            info = json.loads(filename.read_bytes())
            require(record.fields["sha256"] == info["sha256"], "Stale block evidence")
            items.append(read_original(record, blocks=info["blocks"]))
            proof["cases"][c.key] = info
        equivalent(*items)
        if len(proof["cases"]) % 40 == 0:
            print(len(proof["cases"]), "of", len(trials), "original histories", flush=True)
    require(len(proof["cases"]) == 640, "Missing full original trajectory")
    out = work/"days.json.gz"
    if write and not out.exists():
        write_atomic(out, encode(proof))
    require(json.loads(gzip.decompress(out.read_bytes())) == proof, "Inconsistent combined original evidence")
    return proof


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder", type=Path, default=DEFAULT)
    parser.add_argument("--original", type=Path, default=ORIGINAL)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    originals(args.original, args.folder, args.write)
