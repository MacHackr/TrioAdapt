"""Verify integer TA-04 selection measurements against complete, separately exported development traces."""
import argparse
import json
import os
from pathlib import Path
from statistics import median
import struct
import subprocess
import time

from campaign import PRODUCT, write_atomic
from forecast_search import rank, verify
from metrics import Case, DAY, HOUR, START, WINDOW, parse, timing


def tape(rows):
    checksum = 0xCBF29CE484222325
    keys = ("peripheral", "hepatic", "absorption", "grams", "reported", "noise")
    for row in rows:
        words = struct.unpack("<6Q", struct.pack("<6d", *(row[k] for k in keys)))
        for part in words + (int(row["cgm"] is None),):
            checksum = ((checksum ^ part) * 0x100000001B3) & 0xFFFFFFFFFFFFFFFF
    return format(checksum, "x")


def independent(case, output):
    rows = parse(output)
    assessed = rows[START:]
    values = [r["cgm"] for r in assessed if r["cgm"] is not None]
    d2 = [r["cgm"] for r in assessed[DAY:2*DAY] if r["cgm"] is not None]
    pre = median(r["factor"] for r in rows[START-DAY:START])
    scene = case.scenario
    time_values = timing(scene, [r["factor"] for r in assessed], pre)
    counts = dict(subject=case.subject, seed=case.seed, scenario=scene, policy=case.policy, tape=tape(rows),
                  observed=len(values), outside=len(values) - sum(70 <= x <= 180 for x in values),
                  low=sum(x < 70 for x in values), veryLow=sum(x < 54 for x in values),
                  modelLow=sum(r["plasma"] < 70 for r in assessed), modelVeryLow=sum(r["plasma"] < 54 for r in assessed),
                  dayTwo=len(d2), dayTwoOutside=len(d2) - sum(70 <= x <= 180 for x in d2),
                  rescues=sum(r["rescue"] > 0 for r in assessed),
                  edits=sum(r["review"] in ("up", "down") for r in assessed),
                  prevented=sum(r["review"] in ("blocked", "limit") for r in assessed),
                  reactionSteps=0, returnSteps=0, falseShift=0)
    if case.policy == "fixed":
        if scene not in ("stable", "unannounced", "gap", "bias", "compression", "briefUp", "briefDown"):
            hours = 72 if scene == "reverse" else 24 if scene.startswith("pulse") else 144
            counts["reactionSteps"] = round((time_values["response_h"] or hours) * HOUR)
        if scene.startswith(("brief", "pulse")):
            after = 6 * DAY - (WINDOW if scene.startswith("brief") else DAY)
            counts["returnSteps"] = round((time_values["return_h"] or after / HOUR) * HOUR)
        counts["falseShift"] = time_values["false_shift"] or 0
    return counts


def audit(binary, cache, all_rows):
    cache.mkdir(parents=True, exist_ok=True)
    env = {**os.environ, "TZ": "Europe/Berlin"}
    start, checked = time.monotonic(), 0
    for stage in (1, 2):
        baseline = None
        for index, arm in [(-1, "adapt"), (0, "combined")]:
            path = cache / f"s{stage}-{index}.json"
            if not path.exists():
                raw = subprocess.check_output([binary, "forecast-search", str(index), str(stage)], env=env, timeout=600)
                write_atomic(path, raw)
            result = json.loads(path.read_bytes())
            rows = verify(result, stage, index, baseline)
            if baseline is None:
                baseline = rows
            else:
                rank(result, baseline)
            for key, counts in sorted(rows.items()):
                if not all_rows and stage == 2 and (key[0] not in (2, 902) or key[1] != 9021):
                    continue
                case = Case(arm, *key, "development")
                raw = subprocess.check_output([binary, *case.arguments], env=env, timeout=120)
                actual = independent(case, raw)
                if counts != actual:
                    diff = {k: (v, actual.get(k)) for k, v in counts.items() if v != actual.get(k)}
                    raise ValueError(f"{case.key}: inconsistent fast path {diff}")
                checked += 1
                if checked % 50 == 0:
                    print(f"{checked} complete traces and all stimulus words matched in {time.monotonic() - start:.1f}s", flush=True)
            print(f"Stage {stage} index {index} verified, cumulative cases {checked}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, default=PRODUCT)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--all", action="store_true", help="Compare all 1,092 traces, including every second-stage case")
    args = parser.parse_args()
    audit(args.binary, args.cache, args.all)
