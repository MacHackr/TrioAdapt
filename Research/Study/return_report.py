"""TA-28. Reconstruct the diagnostic return paths or check the sealed projections offline."""
from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import replace
import gzip
import json
from math import fsum, isfinite
import re

from app_plasma import band, bands, canonical, materialize, reconstruct
from clock_report import pack_bytes
from exposure import RESULTS, table
from metrics import DAY, LENGTH, START, parse
import original_archive
from return_replay import CACHE, CONTROL, END, FROZEN, TEMPLATE, WRITER, cases, require, sha, split_pair
from signal_report import SIZES, input_bytes, sources

FOLDER = RESULTS/"TA28"
SPAN = LENGTH-END
METRICS = ("target", "low70", "low54", "high", "model_target", "model_low70", "model_low54", "model_high",
           "rescues", "distance")
PAIR = ("control", "trio", "adjusted")
VALID = ("sensor", "plasma", "rescue", "all_ok", "all_equal", "better")


def ticks(values):
    return [i for i, x in enumerate(values[START:]) if x["rescue"] > 0]


def originals(plan, evidence):
    series = plan+"-trio"
    folder = original_archive.HOME/series
    receipt = json.loads(input_bytes(folder/"index.json", evidence))
    path, expected, groups = original_archive.inputs(series)
    require(receipt == original_archive.receipt(series, path, expected, groups, folder), "Different reference archive")
    selected = {replace(c, arm="trio") for c in cases(plan)}
    output = {}
    for name, group in groups.items():
        data = (folder/name).read_bytes()
        require(sha(data) == receipt["outputs"][name], "Different reference group")
        for record, payload in original_archive.extract(data, group):
            if record.case in selected:
                output[record.case] = ticks(parse(payload))
    require(output.keys() == selected, "Missing Trio times")
    return output


def project(case, expected, reference_instants):
    path = CACHE/(case.key+".csv.gz")
    require(path.is_file() and not path.is_symlink(), "Missing or linked state pair")
    a, b, changed, prefix = split_pair(gzip.decompress(path.read_bytes()), expected["sha256"])
    return dict(control=expected["sha256"], prefix=prefix, changed=changed,
                control_ticks=ticks(a), trio_ticks=reference_instants, reset_ticks=ticks(b),
                cgm=[x["cgm"] for x in b[END:]], zones=bands(x["plasma"] for x in b[END:]),
                factors=[x["factor"] for x in b[END:]],
                uncertainty=[a[START]["uncertainty"], b[END]["uncertainty"]])


def expand(record, control, trio):
    require(record.keys() == {"control", "prefix", "changed", "control_ticks", "trio_ticks", "reset_ticks",
                              "cgm", "zones", "factors", "uncertainty"}, "Wrong fields")
    require(all(re.fullmatch("[0-9a-f]{64}", record[k]) for k in ("control", "prefix", "changed"))
            and record["control"] == control["sha256"], "Wrong raw pair")
    for key in ("control_ticks", "trio_ticks", "reset_ticks"):
        values = record[key]
        require(type(values) is list and all(type(i) is int and 0 <= i < 6*DAY for i in values)
                and sorted(set(values)) == values, "Malformed event clock")
    require(len(record["trio_ticks"]) == trio["rescueCount"] and len(record["control_ticks"]) == control["rescueCount"]
            and [i for i in record["control_ticks"] if i <= DAY] == [i for i in record["reset_ticks"] if i <= DAY],
            "Unexpected rescue history")
    require(len(record["cgm"]) == SPAN and all(type(x) is int and 39 <= x <= 400 for x in record["cgm"]),
            "Wrong diagnostic sensor")
    require(len(record["factors"]) == SPAN and all(type(x) in (float, int) and isfinite(x) and x > 0
                                                 for x in record["factors"]), "Wrong diagnostic factors")
    unc = record["uncertainty"]
    require(len(unc) == 2 and all(type(v) in (float, int) and isfinite(v) and v >= 0 for v in unc)
            and unc[0] == unc[1], "Different restored uncertainty")
    zones = reconstruct(record["zones"], SPAN)
    require(record["factors"][0] == control["factors"][0] and record["cgm"][0] == control["cgm"][DAY]
            and zones[0] == reconstruct(control["changes"])[DAY], "Inconsistent restoration boundary")
    paths = {}
    for label, src in (("control", control), ("trio", trio)):
        paths[label] = (src["cgm"][DAY:], reconstruct(src["changes"])[DAY:], src["factors"][DAY:],
                        src["factors"][0], record[label+"_ticks"])
    paths["reset"] = (record["cgm"], zones, record["factors"], control["factors"][0], record["reset_ticks"])
    return paths


def measures(path, steps):
    sensor, model, factors, prior, events = path
    require(len(sensor) == len(model) == len(factors) == SPAN and steps in (DAY, SPAN), "Incomplete return time")
    def minutes(z):
        require(len(z) == steps and all(i in (0, 1, 2, 3) for i in z), "Invalid band")
        return (5*z.count(2), 5*(z.count(1)+z.count(0)), 5*z.count(0), 5*z.count(3))
    cgm = minutes([band(x) for x in sensor[:steps]])
    plasma = minutes(model[:steps])
    rescues = sum(DAY <= t < DAY+steps for t in events)
    # Mean absolute difference in factor points, scaled by 100. No binary gate uses this measure.
    distance = 100*fsum(abs(x-prior) for x in factors[:steps])/steps
    return dict(zip(METRICS, (*cgm, *plasma, rescues, distance), strict=True))


def contrast(scores, pair):
    require(pair in PAIR, "Bad contrast")
    rhs = "trio" if pair == "trio" else "control"
    return {k: scores["reset"][k]-scores[rhs][k] for k in METRICS}


def judgments(d):
    def passes(prefix):
        return int(d[prefix+"target"] >= 0 and d[prefix+"low70"] <= 0 and d[prefix+"low54"] <= 0)
    sensor, plasma, rescue = passes(""), passes("model_"), int(d["rescues"] <= 0)
    all_ok = sensor*plasma*rescue
    all_equal = int(all(d[k] == 0 for k in METRICS if k != "distance"))
    return dict(sensor=sensor, plasma=plasma, rescue=rescue, all_ok=all_ok,
                all_equal=all_equal, better=all_ok-all_equal)


def render(values):
    return {k: format(v, ".12g") if isinstance(v, float) else v for k, v in values.items()}


def analyze(plan, records, histories):
    trials, diffs, groups, conditions = [], [], [], []
    raw, cells = {}, defaultdict(list)
    for c in cases(plan):
        s, z, event = c.subject, c.seed, c.scenario
        paths = expand(records[c.key], histories[s, z, "adapt"][event], histories[s, z, "trio"][event])
        for length in (DAY, SPAN):
            days = length//DAY
            scores = {k: measures(v, length) for k, v in paths.items()}
            for name, values in scores.items():
                trials.append(dict(plan=plan, subject=s, seed=z, scenario=event, days=days, branch=name,
                                   **render(values)))
            raw[s, z, event, days] = scores
    for (s, z, event, days), scores in raw.items():
        for pair in PAIR:
            if pair == "adjusted" and event == "stable":
                continue
            d = contrast(scores, pair)
            if pair == "adjusted":
                base = contrast(raw[s, z, "stable", days], "control")
                d = {k: v-base[k] for k, v in d.items()}
            flags = judgments(d)
            diffs.append(dict(plan=plan, subject=s, seed=z, scenario=event, days=days, versus=pair,
                              **render(d), **flags))
            cells[event, days, pair].append((d, flags))
    for (event, days, pair), cell in sorted(cells.items()):
        n = len(cell)
        require(n == SIZES[plan], "Incomplete group")
        key = dict(plan=plan, scenario=event, days=days, versus=pair, n=n)
        conditions.append(dict(**key, **{k: sum(f[k] for _, f in cell) for k in VALID}))
        for metric in METRICS:
            values = [d[metric] for d, _ in cell]
            groups.append(dict(**key, metric=metric, mean=format(fsum(values)/n, ".12g"),
                               lower=sum(v < 0 for v in values), equal=values.count(0), higher=sum(v > 0 for v in values)))
    require(len(conditions) == 16 and len(diffs) == 16*SIZES[plan], "Wrong paired design")
    return {"branches": trials, "differences": diffs, "groups": groups, "conditions": conditions}


def build(plan, raw=False, write=False):
    require(not write or raw, "Initial publication requires raw pairs")
    evidence = {}
    _, histories, _ = sources(plan, evidence)
    ref = originals(plan, evidence)
    name = plan+"-reset.json.gz"
    path = FOLDER/name
    require(not path.is_symlink(), "Unexpected projection symlink")
    generated = None
    if raw:
        generated = {c.key: project(c, histories[c.subject, c.seed, "adapt"][c.scenario], ref[replace(c, arm="trio")])
                     for c in cases(plan)}
    packed = pack_bytes(generated) if write and not path.exists() else path.read_bytes()
    plain = gzip.decompress(packed)
    records = json.loads(plain)
    require(canonical(records) == plain and records.keys() == {c.key for c in cases(plan)},
            "Unexpected stored projections")
    if raw:
        require(canonical(generated) == plain, "Raw replays differ from stored projections")
    for c in cases(plan):
        require(records[c.key]["trio_ticks"] == ref[replace(c, arm="trio")], "Mismatched original clock")
    views = analyze(plan, records, histories)
    outputs = {name: packed, **{plan+"-"+k+".csv": table(v) for k, v in views.items()}}
    receipt = dict(format=1, plan=plan, pairs=len(records), base=FROZEN, controller=CONTROL, export=WRITER,
                   template=sha(TEMPLATE.read_bytes()), replay=sha((TEMPLATE.parent/"return_replay.py").read_bytes()),
                   inputs=evidence, outputs={k: sha(v) for k, v in outputs.items()})
    if write:
        FOLDER.mkdir(exist_ok=True)
    for filename, payload in outputs.items():
        materialize(payload, FOLDER/filename, write)
    materialize(canonical(receipt), FOLDER/(plan+".json"), write)
    print(f"{plan}: {len(records)} controls, {len(views['differences'])} paired differences verified.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=(*SIZES, "all"))
    parser.add_argument("--raw", action="store_true")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    for plan in SIZES if args.plan == "all" else (args.plan,):
        build(plan, raw=args.raw, write=args.write)


if __name__ == "__main__":
    main()
