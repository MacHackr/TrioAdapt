"""Paired TA-10b holdout effects and recovery. No optimization, no changes to the earlier 14 conditions."""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
from fractions import Fraction
import json
from pathlib import Path
from statistics import median

from fork_runner import publish, table
from prefix import sha
from prefix_series import encode
from regime_audit import design
from regime_episodes import post_window
from regime_feedback import (GLUCOSE, GROUPS, OUTPUT, SIZE, contrasts, group_id, histories, risks)
from regime_freeze import frozen, reviewed
from regime_selection import identity, summaries
from regime_verify import variants

HERE = Path(__file__).parent
KEYS = ("subject", "seed", "arm", "index", "meal", "review")
CHANGES = ("sustained", "pulse", "separated")
EVENTS = ("rescues", "edits", "blocked", "reductions")
PAIRS = (("joint", "control"), ("long", "control"), ("zero", "control"), ("joint", "long"), ("joint", "zero"))


def event_row(r, base):
    text = ("arm", "meal", "review", "shape", "signal")
    e = {k: v if k in text else json.loads(v) if v else None for k, v in r.items()}
    d = design(base["subject"], base["seed"])
    if (any(e[k] != base[k] for k in KEYS)
            or any(e[k] != d[k] for k in ("shape", "signal", "change", "onset", "duration", "separation"))):
        raise ValueError("Mismatched episode")
    start, stop = post_window(d)
    if ((e["postStart"], e["postEnd"]) != (start, stop) or e["plasma"] != stop-start
            or not 0 <= e["observed"] <= e["plasma"] or bool(e["observed"]) != bool(e["plasma"])):
        raise ValueError("Post-pulse denominator or interval changed")
    for mode, n in (("sensor", e["observed"]), ("plasma", e["plasma"])):
        if not (0 <= e[mode+"VeryLow"] <= e[mode+"Low"] <= n and 0 <= e[mode+"In"] <= n-e[mode+"Low"]):
            raise ValueError("Impossible post-pulse result")
    for key in ("response_h", "wrong_h", "return_h", "second_h", "second_wrong_h"):
        if e[key] is not None and not 6 <= e[key] <= 192:
            raise ValueError("Outside timing horizon")
    if e["review"] == "fixed":
        if (e["first_possible"] != int(e["shape"] not in ("stable", "oscillation"))
                or e["return_possible"] != int(e["shape"] in ("separated", "pulse"))
                or (e["false_shift"] is not None) != (e["shape"] == "stable")):
            raise ValueError("Response denominator changed")
    elif any(e[k] is not None for k in ("first_possible", "response_h", "wrong_h", "return_h", "second_h",
                                        "second_wrong_h", "second_possible", "return_possible", "false_shift")):
        raise ValueError("Profile changes mixed into automatic response time")
    return e


def verify(folder, binary):
    selection = frozen(binary, folder)
    info = identity(binary, json.loads((folder/"search.json").read_bytes()))
    info.update(group="test", design_sha256=sha(encode(histories("test"))))
    reviewed(folder, "test", info, selection)
    rows = summaries(folder/"test.csv")
    v = variants("test", selection)
    means = contrasts(rows, "test", v)
    key = {}
    for arm, index in v[1:]:
        values = risks({g: means[arm, index, g] for g in GROUPS})
        key[arm] = {k: str(x) for k, x in zip("PRAMS", values, strict=True)}
    source = defaultdict(dict)
    with (folder/"test-episodes.csv").open(newline="", encoding="utf-8") as src:
        for record, r in zip(csv.DictReader(src), rows, strict=True):
            e = event_row(record, r)
            cell = group_id(r)
            case = cell, r["subject"], r["seed"]
            source[case][r["arm"]] = (r, e)
    return selection, key, source


def comparison(arms, left, right, post=False):
    first, a = arms[left]
    second, b = arms[right]
    if (any(first[k] != second[k] for k in ("subject", "seed", "meal", "review", "observed"))
            or any(a[k] != b[k] for k in ("shape", "change", "observed", "postStart", "postEnd", "plasma"))):
        raise ValueError("Unpaired conditions")
    if post:
        if not a["plasma"]:
            raise ValueError("No post-pulse observations")
        first, second = a, b
    sensor, plasma = first["observed"], first["plasma"] if post else SIZE
    result = dict(sensorN=sensor, plasmaN=plasma)
    for k in GLUCOSE:
        n = sensor if k.startswith("sensor") else plasma
        result[k] = (Fraction(first[k]*100, n), Fraction(second[k]*100, n))
    for k in (("postRescues", "postEdits") if post else EVENTS):
        result[k] = (Fraction(first[k]), Fraction(second[k]))
    return result


def describe(pairs):
    n = len(pairs)
    if n == 0:
        raise ValueError("Empty group")
    result = dict(histories=n, sensorN=sum(p["sensorN"] for p in pairs), plasmaN=sum(p["plasmaN"] for p in pairs))
    worse = [set(), set()]
    for k in tuple(pairs[0])[2:]:
        values = [p[k] for p in pairs]
        a = sum(x for x, _ in values)
        b = sum(x for _, x in values)
        result[k], result[k+"Base"] = (float(a/n), float(b/n)) if k in GLUCOSE else (int(a), int(b))
        result[k+"Delta"] = float((a-b)/n)
        if k in GLUCOSE:
            bad = {i for i, (x, y) in enumerate(values) if (x < y if k.endswith("In") else x > y)}
            result[k+"Worse"] = len(bad)
            worse[int(k.startswith("plasma"))].update(bad)
        else:
            result[k+"More"] = sum(x > y for x, y in values)
            result[k+"Fewer"] = sum(x < y for x, y in values)
    result.update(sensorWorse=len(worse[0]), plasmaWorse=len(worse[1]), eitherWorse=len(worse[0] | worse[1]))
    return result


def timing(rows):
    if any(r["review"] != "fixed" for r in rows):
        raise ValueError("Intervention present in response estimates")
    result = dict(histories=len(rows))
    for name in ("response", "wrong", "return", "second", "second_wrong"):
        observed = [r[name+"_h"] for r in rows if r[name+"_h"] is not None]
        result[name+"_n"] = len(observed)
        result[name+"_by24"] = sum(t <= 24 for t in observed)
        result[name+"_by48"] = sum(t <= 48 for t in observed)
        result[name+"_median_h"] = median(observed) if observed else None
    for name in ("first", "return", "second"):
        field = name+"_possible"
        result[field] = sum(r[field] for r in rows)
    hit = [r for r in rows if r["return_possible"] and r["response_h"] is not None]
    result.update(stable_n=sum(r["false_shift"] is not None for r in rows),
                  false_shifts=sum(r["false_shift"] == 1 for r in rows),
                  prior_hit=len(hit), return_after_hit=sum(r["return_h"] is not None for r in hit))
    return result


def strata(event):
    shape = event["shape"]
    yield "all", "both"
    yield shape, "both"
    if shape in CHANGES:
        yield shape, "up" if event["change"] > 0 else "down"


def reports(source):
    paired, periods, delays = defaultdict(list), defaultdict(list), defaultdict(list)
    for (cell, _, _), arms in source.items():
        event = arms["control"][1]
        labels = list(strata(event))
        for left, right in PAIRS:
            regular = comparison(arms, left, right)
            post = comparison(arms, left, right, True) if event["plasma"] else None
            for shape, direction in labels:
                key = (*cell, left, right, shape, direction)
                paired[key].append(regular)
                if post is not None and shape != "all":
                    periods[key].append(post)
        if cell[-1] == "fixed":
            for arm, (_, entry) in arms.items():
                for shape, direction in labels:
                    delays[*cell, arm, shape, direction].append(entry)
    if not paired or not periods or not delays:
        raise ValueError("Full reporting requires a pulse window, a fixed profile and matched trials")
    def outcomes(data):
        return [dict(model=m, meal=b, review=r, arm=a, base=c, shape=shape, direction=d, **describe(values))
                for (m, b, r, a, c, shape, d), values in sorted(data.items())]
    response = [dict(model=m, meal=b, review=r, arm=a, shape=shape, direction=d, **timing(values))
                for (m, b, r, a, shape, d), values in sorted(delays.items())]
    return {"effects.csv": table(outcomes(paired)), "post-pulse.csv": table(outcomes(periods)),
            "response.csv": table(response)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--folder", type=Path, default=OUTPUT)
    parser.add_argument("--binary", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    index, key, source = verify(args.folder, args.binary)
    if len(source) != 1536:
        raise ValueError("Incomplete final cohorts")
    tables = reports(source)
    files = [HERE/"REGIME_OUTCOMES.md", Path(__file__), args.folder/"test-audit.json", args.folder/"choice.json"]
    evidence = dict(index=index, totals=key, inputs={p.name: sha(p.read_bytes()) for p in files},
                    outputs={k: sha(data) for k, data in tables.items()})
    for name, result in {**tables, "effects.json": encode(evidence)}.items():
        if args.write:
            publish(args.folder, name, result)
        if (args.folder/name).read_bytes() != result:
            raise ValueError(f"{name}: earlier follow-up differs")
    for arm, values in key.items():
        print(arm, {k: round(float(Fraction(v)), 6) for k, v in values.items()})


if __name__ == "__main__":
    main()
