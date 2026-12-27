"""TA-25c. Build or independently reproduce the exact rule comparisons without running any simulations."""
from __future__ import annotations

import argparse
import csv
import gzip
import json
from pathlib import Path

from analyze import RESULTS
from fork_runner import publish, table
from prefix_series import encode
from review_bounds import GRID
from rule_build import DEFAULT, digest
from rule_controls import CONTROLS, ORIGINAL, SPOT, certificate, compressed, sources
from rule_outcomes import compute
from rule_replay import filename, initial_evidence, play, require_receipt
from stable_bounds import require

DEST = RESULTS/"TA25c"


def keyed(rows, columns, expected):
    keyed_rows = {}
    for row in rows:
        require((row["group"], row["arm"], row["reference"]) == ("primary", "adapt", "trio"), "Wrong TA-23 arm")
        key = tuple(int(row[c]) if c in ("seed", "subject") else row[c] for c in columns)
        require(key not in keyed_rows, "Duplicated conservative evidence")
        keyed_rows[key] = row
    require(len(keyed_rows) == expected, "Missing conservative evidence")
    return keyed_rows


def previous(inputs):
    answers = []
    for name, keys, count in (("TA23/primary-trio-cases.csv", ("rule", "subject", "seed", "scenario"), 12960),
                              ("TA25b/primary-trio-groups.csv", ("rule", "window"), 162)):
        file = RESULTS/name
        inputs[name] = digest(file.read_bytes())
        with file.open(newline="") as src:
            answers.append(keyed(csv.DictReader(src), keys, count))
    return answers


def pack(selected, extra, spots, folder):
    require(set(spots) == set(CONTROLS), "Incomplete direct checks")
    exports, rows = {}, []
    rules = {r.key: r for r in GRID}
    for spot, items in ((False, extra.items()), (True, [((c, SPOT.key), spots[c]) for c in CONTROLS])):
        for (case, rule), item in items:
            key = rules[rule]
            name = filename(case, key, spot)
            require(name not in exports, "Duplicate file")
            exports[name] = (folder/name).read_bytes()
            require(digest(gzip.decompress(exports[name])) == item.row["sha256"], "Export changed during verification")
            used = 0 if spot else sum(choice is item for choice, _ in selected[case].values())
            require(spot or used > 0, "Unused simulation output")
            rows.append(dict(role="spot" if spot else "extra", file=name, rule=rule, arm=case.arm,
                             subject=case.subject, seed=case.seed, scenario=case.scenario,
                             actions=item.daily.actions.translate(str.maketrans("+-.", "UD.")),
                             rules_reusing_this_path=used, sha256=item.row["sha256"]))
    require({p.name for p in folder.iterdir() if p.name != "index.json"} == set(exports), "Unaccounted export")
    require(len(rows) == len(extra)+2, "Wrong export count")
    return exports, rows


def payloads(folder, raw=False, original=ORIGINAL):
    trials, inputs = sources()
    controls = folder/"controls.json"
    if raw:
        _, _, receipt = certificate(folder, original=original)
    else:
        receipt = json.loads(controls.read_bytes())
    require_receipt(receipt, trials, inputs)
    file = folder/"days.json.gz"
    histories = initial_evidence(trials, inputs, file)
    choices = [c for c in trials if c.policy == "standard"]
    selected, extra, spots = play(histories, choices, folder/"exports", check_spots=True)
    require(len(selected) == 320 and sum(map(len, selected.values())) == 25920, "Missing rule worlds")
    exports, launches = pack(selected, extra, spots, folder/"exports")
    results = compute(histories, selected, *previous(inputs))
    index = encode(dict(outputs={name: digest(raw) for name, raw in exports.items()}))
    main = {"controls.json": encode(receipt), "days.json.gz": file.read_bytes(), "launches.csv": table(launches)}
    for label, rows in results.items():
        data = table(rows)
        if label == "assignments":
            main[label+".csv.gz"] = compressed(data)
        else:
            main[label+".csv"] = data
    main["report.json"] = encode(dict(inputs=inputs, export_index=digest(index), original_histories=len(histories),
                                      extra=len(extra), independent_checks=len(spots), daily_worlds=len(selected)*len(GRID),
                                      rows={name: len(rows) for name, rows in results.items()},
                                      outputs={name: digest(blob) for name, blob in main.items()}))
    return main, {**exports, "index.json": index}


def compare(folder, payloads, write):
    if write:
        folder.mkdir(parents=True, exist_ok=True)
    for name, data in payloads.items():
        path = folder / name
        require(not path.is_symlink(), "Unexpected result symlink")
        if write:
            publish(folder, name, data)
        require(path.read_bytes() == data, "Different result "+name)


def report(work=None, original=ORIGINAL, write=False, output=DEST):
    require(not write or work is not None, "A fresh replay is required for writing")
    main, exports = payloads(work if work is not None else output, work is not None, original)
    compare(output/"exports", exports, write)
    compare(output, main, write)
    print("TA-25c verified. 25,920 daily worlds, 12,960 paired matches,", len(exports)-3, "new paths and 2 spots.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--work", type=Path, nargs="?", const=DEFAULT)
    parser.add_argument("--original", type=Path, default=ORIGINAL)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    report(args.work, args.original, args.write)
