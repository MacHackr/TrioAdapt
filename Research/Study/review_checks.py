"""TA-23. External checks against simulated alternatives, never additional inputs to the 81 rules."""
from __future__ import annotations

import argparse
from dataclasses import replace
from itertools import groupby

from analyze import RESULTS, dataset
from campaign import cases
from fork_runner import publish, table
from necessity import MASKS, partition
from prefix import sha
from prefix_series import encode
from regime_freeze import frozen
from review_bounds import RULES, STANDARD, archived, days, identify, trace
from schedule_analysis import DEST, FIVE, archive, job, read
from schedule_cases import PLANS, predictions

OUTPUT = RESULTS / "TA23"


def save(name, data, facts, write, folder=OUTPUT):
    if write:
        folder.mkdir(exist_ok=True)
    data = {name + "-" + key + ".csv": table(rows) for key, rows in data.items()}
    data[name + ".json"] = encode(dict(**facts, outputs={k: sha(v) for k, v in data.items()}))
    for file, payload in data.items():
        if write:
            publish(folder, file, payload)
        if (folder/file).read_bytes() != payload:
            raise ValueError(f"{file}: different output")


def summarize(group, label, rows):
    return dict(group=group, target=label, n=len(rows),
                complete=sum(b.complete for b, _ in rows),
                count_exact=sum(b.lower == b.upper for b, _ in rows),
                identified_days=sum(len(b.daily) for b, _ in rows),
                identified_decisions=sum(len(b.actions) for b, _ in rows),
                lower=sum(b.lower for b, _ in rows),
                realized=sum(a.executed.bit_count() for _, a in rows),
                upper=sum(b.upper for b, _ in rows))


def verify_schedules(plan, response):
    prior = predictions(plan)
    alternatives = archive(plan, prior, response)
    raw = groupby(read(DEST / (plan + ".csv")), key=job)
    checked = {m: [] for m in MASKS}
    for (case, branches), (key, records) in zip(alternatives.items(), raw, strict=True):
        if case != key:
            raise ValueError("Wrong order of evidence")
        source = (archived(prior[replace(case, policy="standard")], "standard"),
                  archived(prior[case], "fixed"))
        # Potential directions are a separate archived record, including days with no offer.
        labels = {int(r["offered"]): r["potential"] for r in records}
        for mask, branch in partition(branches).items():
            bound = identify(source, STANDARD, mask)
            actual = trace(days(branch.loss), STANDARD, mask)
            if (actual.executed != branch.executed or actual.possible != branch.possible
                    or "".join(FIVE[x] for x in actual.potential) != labels[branch.offered]):
                raise ValueError(f"{case.key}/{mask}: unexpected schedule or review directions")
            bound.verify(actual)
            checked[mask].append((bound, actual))
    return [summarize(plan, str(m), checked[m]) for m in MASKS]


def check_schedules(write):
    rows = []
    response = frozen()
    for plan in PLANS:
        rows.extend(verify_schedules(plan, response))
        print(plan, sum(r["n"] for r in rows if r["group"] == plan), "calendars")
    if len(rows) != 160 or sum(r["n"] for r in rows) != 66560:
        raise ValueError("Incomplete TA-12 calendar matrix")
    hashes = {p: sha((DEST / (p + ".json")).read_bytes()) for p in PLANS}
    save("check-calendars", dict(groups=rows), dict(schedules=66560, manifests=hashes), write)


def alternatives(arm, data):
    controls = {"strict": [], "lenient": []}
    for case in cases("settings", [arm]):
        other = replace(case, policy="lenient" if case.policy == "strict" else "strict")
        if data[case]["stimuli"] != data[other]["stimuli"]:
            raise ValueError("Unpaired settings case")
        source = archived(data[case], case.policy)
        bound = identify((source,), RULES[other.policy])
        actual = archived(data[other], other.policy)
        bound.verify(actual)
        controls[other.policy].append((bound, actual))
    return [summarize(arm, policy, pairs) for policy, pairs in controls.items()]


def check_settings(reference, write):
    data = dataset("settings", "trio" if reference else "ablation")
    arms = ("trio",) if reference else ("adapt", "ablation")
    rows = [r for arm in arms for r in alternatives(arm, data)]
    if not all(r["n"] == 32 for r in rows):
        raise ValueError("Incomplete settings matrix")
    n = sum(r["n"] for r in rows)
    file = "settings-trio.csv" if reference else "settings-adapt-ablation.csv"
    save("check-settings-" + ("trio" if reference else "internal"), dict(groups=rows),
         dict(contrasts=n, source=file, source_sha256=sha((RESULTS/"TA01"/file).read_bytes())), write)
    print(n, "settings contrasts")


def run(task, write=False):
    if task == "all" and write:
        raise ValueError("Only individual checks can be written")
    if task in ("calendars", "all"):
        check_schedules(write)
    for name in ("internal", "trio"):
        if task in (name, "all"):
            check_settings(name == "trio", write)
    print("verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=("internal", "trio", "calendars", "all"))
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    run(args.task, args.write)
