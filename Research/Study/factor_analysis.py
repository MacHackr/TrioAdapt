"""Prepare the predeclared TA-16 tables. No search and no arithmetic on partially measured groups."""
from __future__ import annotations

import argparse
from dataclasses import replace

from analyze import RESULTS, dataset, meal_dataset
from campaign import ROOT, cases
from factor_bounds import DOWN, LEARNING, LIMITS, UP, Observation, contrast, summarize
from fork_runner import publish, table
from inference import event_horizon, load
from original_replay import matrix
from prefix import sha
from prefix_series import encode
from schedule_cases import FILTERS, HERE, PLANS, conditions, predictions

DEST = RESULTS / "TA16"
STUDIES = (*PLANS, "stress")
KEYS = ("by24", "by_end")
EXPECTED = dict(primary=1280, transfer=640, validation=320, coordination=256, offset=320, stress=720)
SOURCES = ROOT/"Trio/Sources"


def methods(plan):
    if plan not in STUDIES:
        raise ValueError(f"{plan}: unregistered exposure group")
    return LEARNING[1:] if plan == "coordination" else LEARNING


def inputs(plan, trio=False, root=RESULTS):
    if plan == "stress":
        values = dataset(plan, "ablation", root)
        values.update(meal_dataset(plan, "memory", "combined", root))
        values.update(load(root/"TA10/Reference/stress.csv", cases(plan, FILTERS)))
    else:
        values = predictions(plan, root)
    active = methods(plan)
    if trio:
        path, design = matrix(plan, "trio")
        values.update(load(root/path, design))
        active += ("trio",)
    required = cases(plan, active)
    result = {c: values[c] for c in required}
    for c, row in result.items():
        first = result[replace(c, arm=active[0])]
        if row["stimuli"] != first["stimuli"]:
            raise ValueError(f"{c.key}: unpaired external events")
        low, high = LIMITS[c.arm]
        for field in ("pre_factor", "last_factor"):
            if not low <= row[field] <= high:
                raise ValueError(f"{c.key}: unexpected {field} outside the scale")
        if plan != "stress":
            stable = result[replace(c, scenario="stable", policy="fixed")]
            # The full exposure hash includes the imposed change itself. It must match
            # within the same event, never between e.g. a pulse and its stable twin.
            if row["pre_factor"] != stable["pre_factor"]:
                raise ValueError(f"{c.key}: different run-in median")
            if row["stimuli"] != result[replace(c, policy="fixed")]["stimuli"]:
                raise ValueError(f"{c.key}: external series differs by policy")
    return result


def signals(plan, arms, values):
    scores = {}
    for c in cases(plan, arms):
        horizon = event_horizon(c.scenario)
        if (horizon is not None) != (c.scenario in UP + DOWN):
            raise ValueError("Inconsistent case classification")
        if horizon is None:
            continue
        outcome = Observation.measure(c, values[c])
        if outcome.event_hours != horizon:
            raise ValueError("Inconsistent event clock")
        scores[c] = outcome
    if len(scores) * len(methods(plan)) != EXPECTED[plan] * len(arms):
        raise ValueError("Incomplete set of directional tests")
    return scores


def groups(plan, observations):
    for group in (("stress",) if plan == "stress" else conditions(plan)):
        for score in observations.values():
            c = score.case
            if (group == "offset-low" and c.seed != 9301) or (group == "offset-high" and c.seed != 9302):
                continue
            yield (group, c.arm, c.scenario, c.policy), score


def aggregate(plan, observed, reference=None):
    combined = {}
    for key, value in groups(plan, observed):
        combined.setdefault(key, []).append(value)
    summaries, contrasts = [], []
    for (group, arm, scenario, policy), values in combined.items():
        horizon = values[0].event_hours
        for period, hours in zip(KEYS, (min(24, horizon), horizon), strict=True):
            labels = dict(group=group, arm=arm, scenario=scenario, policy=policy, period=period, hours=hours)
            summaries.append({**labels, **summarize(values, hours)})
            if reference is not None:
                pairs = [(value, reference[replace(value.case, arm="trio")]) for value in values]
                contrasts.append({**labels, **contrast(pairs, hours)})
    return summaries, contrasts


def basis():
    # A numerical change to the actual clamping points requires a new diagnostic.
    base = SOURCES/"APS/TrioAdapt"
    code = {
        SOURCES/"Models/Preferences.swift": ["var autosensMax: Decimal = 1.2", "var autosensMin: Decimal = 0.7"],
        SOURCES/"APS/OpenAPSSwift/Autosens/AutosensGenerator.swift": [
            "ratio.clamp(lowerBound: profile.autosensMin, upperBound: profile.autosensMax)",
            "ratio = ratio.rounded(scale: 2)"
        ],
        base/"Reference.swift": ["Double(cached?.ratio ?? 1)", "dynamicVariables == nil ? autosens.ratio"],
        base/"Control/NeedEstimator.swift": ["factor = min(1.45, max(0.65,"],
        base/"Control/ReversibleEstimate.swift": ["factor = min(1.45, max(0.65,"],
        base/"Control/RegimeController.swift": ["return min(minimum < 78 ? 1 : 1.45, max(0.65,"],
    }
    for path, tokens in code.items():
        if not all(token in path.read_text() for token in tokens):
            raise ValueError(f"Revisit the assumed scale in {path.name}")
    tools = ("FACTOR_BOUNDS.md", "factor_bounds.py", "factor_analysis.py", "factor_verify.py", "campaign.py",
             "inference.py", "metrics.py", "schedule_cases.py", "analyze.py", "original_replay.py")
    return {str(p.relative_to(ROOT)): sha(p.read_bytes()) for p in (*code, *(HERE/f for f in tools))}


def output(plan, trio=False, root=RESULTS):
    values = inputs(plan, trio, root)
    current = signals(plan, methods(plan), values)
    selected = signals(plan, ("trio",), values) if trio else current
    summary, _ = aggregate(plan, selected)
    files = {"signals.csv": table([v.record() for v in selected.values()]), "groups.csv": table(summary)}
    if trio:
        _, comparisons = aggregate(plan, current, selected)
        files["contrasts.csv"] = table(comparisons)
    index = dict(plan=plan, stage="trio" if trio else "controllers", sources=basis(),
                 limits=LIMITS, checked=len(values), directional=len(selected),
                 table_inputs=sha(encode({c.key: row for c, row in values.items()})),
                 outputs={k: sha(data) for k, data in files.items()})
    return files, index


def report(plan, trio, write, root=RESULTS, dest=DEST):
    if trio:
        report(plan, False, False, root, dest)
    files, index = output(plan, trio, root)
    label = plan+"-"+index["stage"]
    payload = {label+"-"+k: blob for k, blob in files.items()}
    payload[label+".json"] = encode(index)
    if write:
        dest.mkdir(exist_ok=True, parents=True)
        for name, blob in payload.items():
            publish(dest, name, blob)
    for name, blob in payload.items():
        if (dest/name).read_bytes() != blob:
            raise ValueError(f"{name}: calculated output differs")
    print(f"{label} | {index['directional']}/{index['checked']} | {sha(encode(index))}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plans", nargs="+", choices=STUDIES)
    parser.add_argument("--trio", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for plan in args.plans:
        report(plan, args.trio, args.write)


if __name__ == "__main__":
    main()
