"""TA-24. Build and verify paired, display-only clocks from the locked simulations."""
from __future__ import annotations

import argparse
from dataclasses import replace
import gzip
import io
import json
from statistics import median

from app_data import audit_record, block, DESTINATION, FAMILIES
from app_plasma import PLASMA, bands, canonical, materialize, pack, verify
from campaign import BUILD
from clock_overlap import slices, summarize
from exposure import ARMS, digest, read, source, table
from metrics import DAY, START, parse, score
from original_replay import matrix
from paired_runner import fetch
from analyze import RESULTS

EXPECTED = {"primary": 320, "stress": 256, "transfer": 160, "validation": 80,
            "cadence": 40, "coordination": 80, "offset": 80}
SIGNALS = ("sensor", "model")
FOLDER = RESULTS / "TA24"
FORMAT = 1


def raw_trace(plan, case):
    if case.arm != ARMS[plan] or case.option != "nominal":
        raise ValueError("Not a designated clock comparison")
    if plan in ("coordination", "offset"):
        return fetch(plan, case, BUILD)
    folder = "confirm" if plan in ("primary", "stress") else plan
    return gzip.decompress((BUILD/folder/"traces"/(case.key+".csv.gz")).read_bytes())


def project(raw, case, row):
    scored = score(case, raw)
    if scored["sha256"] != row["sha256"] or scored["stimuli"] != row["stimuli"]:
        raise ValueError("Raw timeline does not reproduce the archived inputs")
    values = parse(raw)
    assessed = values[START:]
    return dict(sha256=row["sha256"], cgm=[x["cgm"] for x in assessed],
                factors=[x["factor"] for x in assessed],
                preFactor=median(x["factor"] for x in values[START-DAY:START]),
                edits=[i for i, x in enumerate(assessed) if x["review"] in ("up", "down")],
                rescueCount=sum(x["rescue"] > 0 for x in assessed),
                changes=bands(x["plasma"] for x in assessed))


def verify_record(trace, case, expected):
    sensor = dict(trace)
    projection = dict(sha256=sensor["sha256"], changes=sensor.pop("changes"))
    if (type(sensor["rescueCount"]) is not int or type(sensor["preFactor"]) not in (int, float)
            or any(type(x) not in (int, float) for x in sensor["factors"])):
        raise ValueError("Non-numeric display data")
    audit_record(sensor, case, expected)
    verify(sensor, projection, expected)


def pack_bytes(payload):
    output = io.BytesIO()
    with gzip.GzipFile(fileobj=output, mode="wb", mtime=0, filename="", compresslevel=6) as stream:
        stream.write(canonical(payload))
    return output.getvalue()


def read_pack(data, plan, cases):
    raw = gzip.decompress(data)
    obj = json.loads(raw)
    if (type(obj) is not dict or set(obj) != {"format", "plan", "arm", "cases"}
            or type(obj["format"]) is not int or obj["format"] != FORMAT
            or obj["plan"] != plan or obj["arm"] != ARMS[plan] or type(obj["cases"]) is not dict
            or set(obj["cases"]) != {case.key for case in cases} or canonical(obj) != raw):
        raise ValueError("Malformed or incomplete learner pack")
    return obj["cases"]


def original_clocks(plan, cases, original, inputs):
    results = {}
    code = FAMILIES[plan][0]
    for subject, seed in sorted({(x.subject, x.seed) for x in cases}):
        # Reuse the complete clock, lag, trace and published count checks of the app.
        _, a, b = pack(plan, subject, seed, original)
        filename = f"{code}-{subject}-{seed}"
        sensor = (DESTINATION / (filename+".json")).read_bytes()
        model = (PLASMA / (filename+"-zones.json")).read_bytes()
        if a != {filename+"-zones.json": digest(model)} or b != {filename+".json": digest(sensor)}:
            raise ValueError("Display files changed after verification")
        inputs.update(a)
        inputs.update(b)
        s, m = json.loads(sensor)["cases"], json.loads(model)["cases"]
        for key, c in block(plan, subject, seed).items():
            results[c] = dict(s[key], changes=m[key]["changes"])
    if set(results) != set(cases):
        raise ValueError("Unexpected iPhone projection set")
    return results


def generate(plan, cases, left):
    archive = {}
    for case in cases:
        archive[case.key] = project(raw_trace(plan, case), case, left[case])
    return dict(format=FORMAT, plan=plan, arm=ARMS[plan], cases=archive)


def build(plan, raw=False, write=False):
    if write and not raw:
        raise ValueError("Initial production requires raw histories")
    inputs = {}
    spec = matrix(plan, "trio")
    original, left = read(RESULTS, spec, inputs), read(RESULTS, source(plan), inputs)
    cases = spec[1]
    matches = {c: replace(c, arm=ARMS[plan]) for c in cases}
    if len(matches) != EXPECTED[plan] or any(original[c]["stimuli"] != left[t]["stimuli"] for c, t in matches.items()):
        raise ValueError("Unpaired design")
    clocks = original_clocks(plan, cases, original, inputs)
    name = plan+"-learner.json.gz"
    path = FOLDER/name
    if path.is_symlink():
        raise ValueError("Unexpected clock symlink")
    new = generate(plan, matches.values(), left) if raw else None
    data = pack_bytes(new) if write and not path.exists() else path.read_bytes()
    learned = read_pack(data, plan, matches.values())
    if raw and canonical(learned) != canonical(new["cases"]):
        raise ValueError("Learner clocks differ from the raw projections")
    rows = []
    for c, t in matches.items():
        a, b = learned[t.key], clocks[c]
        verify_record(a, t, left[t])
        offset = {9301: "lower", 9302: "higher"}[c.seed] if plan == "offset" else ""
        for signal in SIGNALS:
            result = slices(b, a, signal, original[c], left[t])
            rows.extend(dict(plan=plan, arm=t.arm, subject=c.subject, seed=c.seed, scenario=c.scenario,
                             policy=c.policy, offset=offset, signal=signal, **r) for r in result)
    groups = summarize(rows)
    if len(rows) != len(matches)*14 or sum(g["pairs"] for g in groups) != len(rows):
        raise ValueError("Missing or repeated slices")
    outputs = {name: data, plan+"-pairs.csv": table(rows), plan+"-groups.csv": table(groups)}
    receipt = dict(format=FORMAT, plan=plan, arm=ARMS[plan], cases=len(matches), inputs=inputs,
                   rows=len(rows), groups=len(groups), outputs={k: digest(v) for k, v in outputs.items()})
    if write:
        FOLDER.mkdir(exist_ok=True)
    for name, payload in outputs.items():
        materialize(payload, FOLDER/name, write)
    materialize(canonical(receipt), FOLDER/(plan+".json"), write)
    print(f"{plan}: {len(matches)} pairs, {len(rows)} paired slices, {len(groups)} groups verified.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=(*EXPECTED, "all"))
    parser.add_argument("--raw", action="store_true", help="Also compare to the unmodified raw learner histories")
    parser.add_argument("--write", action="store_true", help="Publish once from complete raw data")
    args = parser.parse_args()
    if args.plan == "all" and args.write:
        parser.error("Publish one family at a time")
    for plan in EXPECTED if args.plan == "all" else (args.plan,):
        build(plan, raw=args.raw, write=args.write)


if __name__ == "__main__":
    main()
