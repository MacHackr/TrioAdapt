"""Descriptive audit of the existing low-time, run-length and rescue counts. See EXPOSURE.md."""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
from dataclasses import replace
from hashlib import sha256
import io
from pathlib import Path

from analyze import FORECAST_ARMS, MEAL_ARMS, RESULTS
from campaign import cases
from fork_runner import publish
from inference import INTERVALS, count_at, load
from original_replay import DYNAMIC, FOLDERS, matrix
from prefix_series import encode


# One specified controller per plan. In TA-02 the same primary rows are reused.
ARMS = {
    "primary": "adapt", "stress": "adapt", "settings": "adapt", "model": "adapt",
    "transfer": "adapt", "validation": "combined", "cadence": "combined",
    "coordination": "memory", "offset": "regime",
}
CONTRASTS = tuple((plan, "trio") for plan in ARMS) + tuple(("primary", arm) for arm in DYNAMIC)
GROUP = ("plan", "arm", "against", "scenario", "policy", "option", "offset")
COUNTS = ("episodes70", "episodes54", "longest_low_min", "edits", "rescues")
METRICS = ("target_min", "low70_min", "low54_min", "plasma_low70_min", *COUNTS)


def source(plan):
    """Load every arm of the specified input file, including the unused controls."""
    folder = Path(FOLDERS[plan])
    if plan == "offset":
        from offset_runner import expected
        return folder / "predictors.csv", expected()
    if plan == "coordination":
        variants = MEAL_ARMS
    elif plan == "validation":
        variants = FORECAST_ARMS
    elif plan == "cadence":
        variants = ("combined",)
    else:
        variants = ("adapt", "ablation")
    return folder / f"{plan}-{'-'.join(variants)}.csv", cases(plan, variants)


def digest(data):
    return sha256(data).hexdigest()


def read(root, spec, inputs):
    name, planned = spec
    path = root / name
    if path.is_symlink() or not path.is_file() or path.with_suffix(".partial.csv").exists():
        raise ValueError(f"{name}: require a unique complete source")
    raw = path.read_bytes()
    rows = load(path, planned)
    if path.read_bytes() != raw:
        raise ValueError(f"{name}: changed during reading")
    inputs[name.as_posix()] = digest(raw)
    return rows


def metrics(row):
    """Count in 5-minute ticks, requiring physically possible counts of disjoint runs."""
    observed = count_at(row["coverage"], INTERVALS)
    result = dict(observed_min=observed * 5, target_min=5 * count_at(row["tir"], observed),
                  low70_min=5 * count_at(row["tbr70"], observed),
                  low54_min=5 * count_at(row["tbr54"], observed),
                  plasma_low70_min=5 * count_at(row["plasma_tbr70"], INTERVALS))
    for k in COUNTS:
        v = row[k]
        if v < 0 or int(v) != v:
            raise ValueError(f"Bad count {k}")
        result[k] = int(v)
    low, deep, longest = result["low70_min"], result["low54_min"], result["longest_low_min"]
    n, m = result["episodes70"], result["episodes54"]
    # Several separated <54 runs can occur within a single <70 run.
    if not (deep <= low and 15 * m <= deep and 15 * n <= low and longest <= low
            and longest % 5 == 0 and bool(longest) == bool(low) and (longest >= 15) == bool(n)
            and (not m or n) and (not n or longest + 15 * (n - 1) <= low)):
        raise ValueError("Inconsistent low runs")
    return result


def compare(left, right):
    if left["stimuli"] != right["stimuli"]:
        raise ValueError("Unpaired disturbances")
    a, b = metrics(left), metrics(right)
    if a["observed_min"] != b["observed_min"]:
        raise ValueError("Different time at risk")
    d = {k: a[k] - b[k] for k in METRICS}
    reduced = d["low70_min"] < 0
    more = d["episodes70"] > 0
    longer = d["longest_low_min"] > 0
    more_rescues = d["rescues"] > 0
    any_rise = more or longer or more_rescues
    saved = d["edits"] < 0 and d["target_min"] >= 0 and d["low70_min"] <= 0 and d["low54_min"] <= 0
    flags = dict(
        lower70_more_runs=reduced and more,
        lower70_longer=reduced and longer,
        lower70_more_rescues=reduced and more_rescues,
        lower70_any=reduced and any_rise,
        equal70_any=d["low70_min"] == 0 and any_rise,
        lower54_more_runs=d["low54_min"] < 0 and d["episodes54"] > 0,
        saved_and_zones=saved,
        saved_and_zones_other_rise=saved and (any_rise or d["episodes54"] > 0),
        lower70_more_plasma=reduced and d["plasma_low70_min"] > 0,
    )
    fields = dict(observed_min=a["observed_min"])
    for k in METRICS:
        fields[k + "_left"], fields[k + "_right"], fields[k + "_delta"] = a[k], b[k], d[k]
    return fields, {k: int(v) for k, v in flags.items()}


def build(plan, reference, root=RESULTS):
    if (plan, reference) not in CONTRASTS:
        raise ValueError("Not a scheduled comparison")
    arm, inputs = ARMS[plan], {}
    spec = matrix(plan, reference)
    right = read(root, spec, inputs)
    left = read(root, source(plan), inputs)
    details = []
    grouped = defaultdict(list)
    for case in spec[1]:
        a, b = left[replace(case, arm=arm)], right[case]
        fields, flags = compare(a, b)
        offset = {9301: "lower", 9302: "higher"}[case.seed] if plan == "offset" else ""
        key = (plan, arm, reference, case.scenario, case.policy, case.option, offset)
        row = dict(zip(GROUP, key, strict=True), subject=case.subject, seed=case.seed, stimuli=b["stimuli"],
                   left_trace=a["sha256"], right_trace=b["sha256"], **fields, **flags)
        details.append(row)
        grouped[key].append(row)

    summaries = []
    for key, rows in grouped.items():
        total = dict(zip(GROUP, key, strict=True), pairs=len(rows), profiles=len({r["subject"] for r in rows}),
                     observed_min=sum(r["observed_min"] for r in rows))
        for k in METRICS:
            for side in ("left", "right"):
                total[k + "_" + side] = sum(r[k + "_" + side] for r in rows)
            ds = [r[k + "_delta"] for r in rows]
            for label, n in (("less", sum(x < 0 for x in ds)), ("equal", ds.count(0)), ("more", sum(x > 0 for x in ds))):
                total[k + "_" + label] = n
        for flag in flags:
            total[flag] = sum(r[flag] for r in rows)
        summaries.append(total)
    return inputs, details, summaries


def table(rows):
    out = io.StringIO(newline="")
    writer = csv.DictWriter(out, fieldnames=tuple(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode()


def run(plan, reference, write=False, root=RESULTS):
    inputs, details, summaries = build(plan, reference, root)
    name = plan + "-" + reference
    data = {name + "-cases.csv": table(details), name + "-groups.csv": table(summaries)}
    data[name + ".json"] = encode(dict(plan=plan, arm=ARMS[plan], reference=reference,
                                       pairs=len(details), groups=len(summaries), inputs=inputs,
                                       outputs={k: digest(v) for k, v in data.items()}))
    folder = root / "Exposure"
    if write:
        folder.mkdir(exist_ok=True)
    for file, payload in data.items():
        if write:
            publish(folder, file, payload)
        if (folder / file).read_bytes() != payload:
            raise ValueError(f"{file}: different output")
    print(f"{name}: {len(details)} paired runs in {len(summaries)} groups verified")
    return len(details)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=(*ARMS, "all"))
    parser.add_argument("--reference", choices=("trio", *DYNAMIC))
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    if args.plan == "all":
        if args.reference or args.write:
            parser.error("Use individual contrasts to publish. 'all' audits all sources read-only.")
        if sum(run(plan, ref) for plan, ref in CONTRASTS) != 1816:
            raise ValueError("Expected 1,816 pairs")
    else:
        run(args.plan, args.reference or "trio", args.write)


if __name__ == "__main__":
    main()
