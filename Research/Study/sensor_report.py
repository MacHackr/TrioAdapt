"""TA-06b factorial decomposition with paired profile intervals, separately for every model and scenario."""
import argparse
from collections import defaultdict
import csv
from dataclasses import replace
from fractions import Fraction
from pathlib import Path

from analyze import RESULTS, dataset
from campaign import write_summary
from factorial import contrasts
from inference import HASH, MAIN_ZONES, Pair, count_at, estimate
from metrics import DAY, SCENARIOS
from sensor import ARMS, DURATION, FAULTS, PLANS, TRACES, sources

MODEL = tuple("plasma_" + z for z in MAIN_ZONES)
COUNTS = (*MAIN_ZONES, *MODEL, "rescues", "rescue_at_least70", "apparent54", "hidden54", "gap54", "response")
NUMERIC = (*COUNTS, "d2_tir", "d2_valid", "valid")
COLUMNS = {"plan", "arm", "subject", "seed", "scenario", "source_sha256", "diagnostic_sha256", "fault", "route", *NUMERIC}
CONTRASTS = {"return": "controller_channel", "forecast": "rescue_channel",
             "interaction": "interaction", "total": "both_vs_ordinary"}


def validate(x, fault, route):
    gap = fault == "gap15" and route[0] == "1"
    if (x["valid"] != DURATION - (36 if gap else 0) or x["d2_valid"] != DAY - (6 if gap else 0)
            or any(not 0 <= x[k] <= DURATION for k in NUMERIC) or x["response"] not in (0, 1)):
        raise ValueError("Invalid coverage or response flag")
    for prefix, total in (("", x["valid"]), ("plasma_", DURATION)):
        if not x[prefix+"tbr54"] <= x[prefix+"tbr70"] <= total - x[prefix+"tir"]:
            raise ValueError("Inconsistent times in range")
    if (x["d2_tir"] > min(x["d2_valid"], x["tir"])
            or x["tir"] - x["d2_tir"] > x["valid"] - x["d2_valid"]
            or x["rescues"] > DURATION // 6 or x["rescue_at_least70"] > x["rescues"]
            or x["gap54"] > DURATION - x["valid"] or x["apparent54"] > x["tbr54"]
            or x["hidden54"] + x["gap54"] > x["plasma_tbr54"]):
        raise ValueError("Event or mismatch count exceeds exposure")


def check_nominal(values, expectation, scenario):
    for name in (*MAIN_ZONES, *MODEL, "d2_tir"):
        n = DAY if name == "d2_tir" else DURATION
        if values[name] != count_at(expectation[name], n):
            raise ValueError(f"{name} differs from original study")
    if (values["rescues"] != expectation["rescues"]
            or values["response"] != expectation["false_shift" if scenario == "stable" else "hit144"]):
        raise ValueError("Nominal events differ from original study")


def load_plan(plan, table, root=RESULTS):
    existing = dataset(plan, "combined", root)
    groups = {}
    seen = set()
    with table.open(newline="") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or set(reader.fieldnames) != COLUMNS or len(reader.fieldnames) != len(COLUMNS):
            raise ValueError("Incorrect TA-06b columns")
        for case in sources(plan):
            current, diagnostic = {}, None
            expected = existing[case]
            twin = existing[replace(case, arm="combined" if case.arm == "adapt" else "adapt")]
            if expected["stimuli"] != twin["stimuli"]:
                raise ValueError("Different ordinary exposures across the methods")
            for fault, route in TRACES:
                row = next(reader, None)
                if (row is None or None in row or row["arm"] != case.arm or row["plan"] != plan
                        or row["subject"] != str(case.subject) or row["seed"] != str(case.seed)
                        or row["scenario"] != case.scenario or row["source_sha256"] != expected["sha256"]
                        or row["fault"] != fault or row["route"] != route):
                    raise ValueError(f"{case.key}: missing or unpaired cell")
                digest = row["diagnostic_sha256"]
                if not HASH.fullmatch(digest) or (diagnostic is not None and digest != diagnostic):
                    raise ValueError("Unpaired channel diagnostics")
                if diagnostic is None:
                    diagnostic = digest
                    if diagnostic in seen:
                        raise ValueError("Reused evidence across cases")
                    seen.add(diagnostic)
                x = {name: int(row[name]) for name in NUMERIC}
                validate(x, fault, route)
                if route == "00":
                    check_nominal(x, expected, case.scenario)
                current[fault, route] = x
            groups[case] = current
        if next(reader, None) is not None:
            raise ValueError("Extra sensor matrix cases")
    return groups


def value(x, metric):
    if metric in MAIN_ZONES:
        return Fraction(100 * x[metric], x["valid"])
    if metric in MODEL:
        return Fraction(100 * x[metric], DURATION)
    if metric == "d2_tir":
        return Fraction(100 * x[metric], x["d2_valid"])
    return Fraction((100 if metric == "response" else 1) * x[metric])


def quartet(rows, fault, metric):
    a = value(rows["ordinary", "00"], metric)
    b, c, d = (value(rows[fault, key], metric) for key in ("10", "01", "11"))
    return contrasts(a, b, c, d)


def report(plan, groups):
    by_scenario = defaultdict(list)
    for case in sources(plan):
        if case.arm == "adapt":
            by_scenario[case.scenario].append(Pair(
                case.subject, case.seed, groups[replace(case, arm="combined")], groups[case]))
    output = []
    for scenario in SCENARIOS:
        pairs = by_scenario[scenario]
        for fault in FAULTS:
            for field in COUNTS + (("d2_tir",) if scenario in ("pulseUp", "pulseDown") else ()):
                name = ("shift_pct" if scenario == "stable" else "response_pct") if field == "response" else field
                header = dict(plan=plan, scenario=scenario, fault=fault, metric=name,
                              pairs=len(pairs), profiles=len({p.subject for p in pairs}))
                effects = {}
                for arm in ARMS:
                    series = [quartet(p.left if arm == "combined" else p.right, fault, field) for p in pairs]
                    for contrast, label in CONTRASTS.items():
                        left, right = zip(*(r[contrast] for r in series), strict=True)
                        output.append({**header, "arm": arm, "contrast": label, **estimate(pairs, left, right)})
                    effects[arm] = [row["total"][0] - row["total"][1] for row in series]
                output.append({**header, "arm": "combined_vs_adapt", "contrast": "difference_of_changes",
                               **estimate(pairs, effects["combined"], effects["adapt"])})
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plans", nargs="+", choices=PLANS, default=PLANS)
    parser.add_argument("--data", type=Path, default=RESULTS)
    parser.add_argument("--output", type=Path, default=RESULTS / "TA06")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for plan in args.plans:
        group = load_plan(plan, args.data / "TA06" / f"sensor-{plan}.csv", args.data)
        summary = report(plan, group)
        write_summary(args.output / f"sensor-{plan}-effects.csv", summary)
        print(f"{plan}: {len(group)} verified sources | {len(summary)} paired effects", flush=True)


if __name__ == "__main__":
    main()
