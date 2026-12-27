"""TA-14 measurement-only effects, joined to Trio only after a complete original series."""
from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import replace

from campaign import ROOT
from deferral import PLANS, SCENARIOS, ZONE
from deferral_archive import archive
from deferral_check import DAYS
from deferral_effects import effect, summarize
from deferral_fit import SELECTION, locked
from deferral_runner import DEST, FOLDER, HERE
from deferral_verify import verify
from fork_runner import publish, table
from metrics import Case, SCENARIOS as SHORT
from necessity import partition
from prefix import sha
from prefix_controls import signature
from prefix_series import encode
from regime_freeze import frozen
from schedule_analysis import DEST as SCHEDULES, archive as schedules
from schedule_cases import RESULTS, ROOTS, original, predictions

OUTPUT = DEST/"Analysis"
INTERNAL = ("reach", "decision", "first", "total")
GROUPS = ("test", *PLANS)


def reconcile(group, pairs, response):
    previous = predictions(group)
    classes = schedules(group, previous, response)
    for pair in pairs:
        t = pair.task
        c = Case(pair.controller, t.subject, t.seed, t.scenario, "fixed")
        if pair.daily["sha256"] != previous[replace(c, policy="standard")]["sha256"]:
            raise ValueError(f"{c.key}: original daily path changed")
        mapping = partition(classes[c])
        for r in (pair.daily, pair.first, pair.bound, pair.learned):
            mark = mapping[r["offered"]]
            losses = tuple(r[k] for k in (*ZONE, "rescues", *DAYS))
            if (r["stimuli"] != previous[c]["stimuli"] or r["executed"] != mark.executed or losses != mark.loss):
                raise ValueError(f"{c.key}: different schedule outcome")


def tabulate(group, pairs, originals=None):
    if not pairs or any(p.task.group != group for p in pairs):
        raise ValueError("Missing or different experiment")
    if group not in GROUPS or (originals is not None and group == "test"):
        raise ValueError("No matching original or test data")
    contrasts = ("system",) if originals is not None else INTERNAL
    scenarios = SCENARIOS if group == "test" else SHORT
    versions = ("all", 9301, 9302) if group == "offset" else ("all",)
    tasks, cells, profiles = [], [], []
    for contrast in contrasts:
        groups = defaultdict(list)
        for p in pairs:
            row = effect(p, contrast, originals)
            tasks.append(row.record())
            groups[p.domain].append(row)
        for domain, records in sorted(groups.items()):
            for condition in versions:
                relevant = [x for x in records if condition == "all" or x.pair.task.seed == condition]
                if {x.pair.task.scenario for x in relevant} != set(scenarios):
                    raise ValueError(f"{domain}: incomplete set of scenarios")
                for scenario in ("all", *scenarios):
                    subset = [x for x in relevant if scenario == "all" or x.pair.task.scenario == scenario]
                    label = dict(condition=condition, scenario=scenario)
                    result = summarize(subset, label)
                    cells.append(result)
                    if contrast in ("decision", "system"):
                        for subject in sorted({x.pair.task.subject for x in subset}):
                            individual = [x for x in subset if x.pair.task.subject == subject]
                            profiles.append(summarize(individual, dict(**label, subject=subject)))
    if len(tasks) != len(contrasts)*len(pairs):
        raise ValueError("Some pairs have not been compared")
    if originals is None:
        def key(r):
            return tuple(r[k] for k in ("model", "controller", "condition", "scenario"))
        check = {key(r): r for r in cells if r["contrast"] == "decision"}
        for row in cells:
            if row["contrast"] == "total":
                for k, v in check[key(row)].items():
                    if k not in ("contrast", "before") and "offers" not in k and v != row[k]:
                        raise ValueError(f"{key(row)}: different total and decision effect for {k}")
    return tasks, cells, profiles


def analysis(group, model, trio=False, response=None):
    pairs, binary = archive(group, model)
    sources = [HERE/name for name in ("DEFERRAL.md", "DEFERRAL_EVALUATION.md", "deferral.py",
               "deferral_effects.py", "deferral_analysis.py", "deferral_archive.py",
               "deferral_fit.py", "deferral_verify.py")]
    sources += [FOLDER/(group+".json"), SELECTION/"choice.json", SELECTION/"verification.json"]
    prior = None
    if group in PLANS:
        if response is None:
            raise ValueError("Earlier cohorts require the verified TA-12 history")
        reconcile(group, pairs, response)
        sources.append(SCHEDULES/(group+".json"))
        if trio:
            prior = original(group)
            sources.append(RESULTS/ROOTS[group]/(group+"-trio.csv"))
    elif trio:
        raise ValueError("The new test stimuli have no unmodified Trio arm")
    rows, cells, profiles = tabulate(group, pairs, prior)
    base = group+("-trio" if trio else "-scheduling")
    files = {base+"-pairs.csv": table(rows), base+"-summary.csv": table(cells),
             base+"-profiles.csv": table(profiles)}
    receipt = dict(group=group, binary_sha256=binary, trio=trio, pairs=len(pairs), comparisons=len(rows),
                   summaries=len(cells), profiles=len(profiles), inputs={str(p.relative_to(ROOT)): signature(p) for p in sources},
                   outputs={k: sha(v) for k, v in files.items()})
    return {**files, base+".json": encode(receipt)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("groups", nargs="+", choices=GROUPS)
    parser.add_argument("--trio", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.trio and "test" in args.groups:
        parser.error("Use --trio only with earlier cohorts")
    model = locked()
    _, proof = verify()
    if proof != (SELECTION/"verification.json").read_bytes():
        raise ValueError("Independent selection check missing")
    if args.write:
        OUTPUT.mkdir(parents=True, exist_ok=True)
    response = frozen() if any(g in PLANS for g in args.groups) else None
    for group in args.groups:
        files = analysis(group, model, args.trio, response)
        for name, blob in files.items():
            if args.write:
                publish(OUTPUT, name, blob)
            if (OUTPUT/name).read_bytes() != blob:
                raise ValueError(f"Different or absent report: {name}")
        print(group, [(name, value.count(b"\n")-1) for name, value in files.items() if name.endswith(".csv")], flush=True)


if __name__ == "__main__":
    main()
