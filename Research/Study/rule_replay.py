"""TA-25c. Execute missing full primary trajectories. Never change a previous feedback path in place."""
from __future__ import annotations

import argparse
from dataclasses import replace
import gzip
import json
from pathlib import Path

from campaign import write_atomic
from inference import HASH
from review_bounds import GRID, STANDARD
from rule_build import BASELINE, DEFAULT, DIGEST, FILE, REVISION, digest
from rule_controls import CONTROLS, ORIGINAL, SPOT, certificate, compressed, execute
from rule_evidence import complete, equivalent, read_extra, read_original
from stable_bounds import require

AFTER = "dbe3f0b1d7bda3c106a8d5747274b624cf75eeba64f75d444d70c62deb0e0cb8"
SEEDS = (4101, 4102, 4103, 4104)


def initial_evidence(trials, inputs, path):
    with gzip.open(path, "rt", encoding="utf-8") as file:
        data = json.load(file)
    require(data["inputs"] == inputs and set(data["cases"]) == {c.key for c in trials}, "Wrong original coverage")
    histories = {}
    for case, record in trials.items():
        cell = data["cases"][case.key]
        require(cell["sha256"] == record.fields["sha256"], "Mismatched original digest")
        histories[case] = read_original(record, blocks=cell["blocks"])
    return histories


def require_receipt(receipt, trials, inputs):
    spec = receipt["build"]
    require(receipt["inputs"] == inputs and receipt["rule"] == STANDARD.key, "Unexpected input or standard rule")
    require((spec["study"], spec["reference"], spec["before"], spec["after"], spec["source"], spec["original_sources"])
            == (REVISION, BASELINE, DIGEST, AFTER, str(FILE), 73), "Unverified synthetic observer")
    require(HASH.fullmatch(spec["binary"]) and spec["compiler"], "Missing build information")
    require(len(receipt["checks"]) == len(CONTROLS), "Incomplete controls")
    for item, case in zip(receipt["checks"], CONTROLS, strict=True):
        require(item["case"] == case.key and item["sha256"] == trials[case].fields["sha256"] and item["bytes"] > 0,
                "Invalid control digest")


def pair(histories, case):
    require(case.policy == "standard", "Only daily copies receive alternative rules")
    return [histories[case], histories[replace(case, policy="fixed")]]


def filename(case, rule, spot=False):
    return ("spot-" if spot else "extra-") + case.key + "-" + rule.key + ".csv.gz"


def acquire(folder, case, rule, program=None, spot=False):
    require(rule in GRID and rule != STANDARD, "Not a grid alternative")
    require(not spot or (case in CONTROLS and rule == SPOT), "Unregistered direct check")
    name = filename(case, rule, spot)
    file = folder/name
    require(not file.is_symlink(), "Nonlocal simulation export")
    if program is not None and not file.exists():
        blob = execute(program, case, rule)
        item = read_extra(case, rule, blob)
        write_atomic(file, compressed(blob))
        print("Saved", name, "edits", item.daily.executed.bit_count(), digest(blob), flush=True)
    require(file.is_file(), f"Missing full simulation: {name}")
    return read_extra(case, rule, gzip.decompress(file.read_bytes()))


def play(archive, choices, folder, program=None, check_spots=False):
    results, extra, spots = {}, {}, {}
    for case in choices:
        before = pair(archive, case)
        proof, additional = complete(before, lambda r: acquire(folder, case, r, program))
        for item in additional:
            extra[case, item.source] = item
        results[case] = proof
        if check_spots and case in CONTROLS:
            direct = acquire(folder, case, SPOT, spot=True)
            selected, events = proof[SPOT]
            equivalent(selected, direct)
            require(direct.daily == events and direct.effects == selected.effects and direct.blocks == selected.blocks,
                    "Direct and reused spot differ")
            spots[case] = direct
    require(len(results) == len(choices), "Duplicate requested case")
    return results, extra, spots


def launch(mode, work, original, seeds):
    target, trials, receipt = certificate(work, original=original)
    require_receipt(receipt, trials, receipt["inputs"])
    folder = work/"exports"
    folder.mkdir(exist_ok=True)
    if mode == "spots":
        for case in CONTROLS:
            item = acquire(folder, case, SPOT, target, True)
            require(item.row["stimuli"] == trials[case].fields["stimuli"], "Changed spot stimuli")
        return
    archive = initial_evidence(trials, receipt["inputs"], work/"days.json.gz")
    choices = [c for c in trials if c.policy == "standard" and c.seed in seeds]
    require(len(choices) == 80*len(seeds), "Incomplete seed selection")
    program = target if mode == "fill" else None
    results, extra, spots = play(archive, choices, folder, program, mode == "check")
    print(len(results)*len(GRID), "daily worlds,", len(extra), "extra launches,", len(spots), "direct spots")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("spots", "fill", "check"))
    parser.add_argument("--folder", type=Path, default=DEFAULT)
    parser.add_argument("--original", type=Path, default=ORIGINAL)
    parser.add_argument("--seeds", type=int, nargs="+", choices=SEEDS, default=SEEDS)
    args = parser.parse_args()
    require(len(set(args.seeds)) == len(args.seeds) and (args.mode == "fill" or tuple(args.seeds) == SEEDS),
            "Only simulate disjoint portions, always verify the whole group")
    launch(args.mode, args.folder.resolve(), args.original.resolve(), args.seeds)


if __name__ == "__main__":
    main()
