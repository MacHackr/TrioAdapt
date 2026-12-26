"""Verify the frozen TA-04 observer and summarize realized-path model errors per profile and horizon."""
import argparse
import csv
from hashlib import sha256
import json
import math
import os
from pathlib import Path
import subprocess

from analyze import RESULTS, dataset
from campaign import PRODUCT, cases, write_summary
from inference import Pair, estimate
from metrics import Case, LENGTH, START

MINUTES = range(30, 211, 30)
MAXIMUM = (LENGTH - START) * 5 // MINUTES.start
ARMS = ("calibrated", "combined")
COUNTS = ("minutes", "observations", "baselineOver20", "adjustedOver20")
TOTALS = ("baselineAbsolute", "adjustedAbsolute")
FIELDS = ("arm", "subject", "scenario", "sha256", *COUNTS, *TOTALS)


def check(scores):
    """Reject missing, reordered or invalid counters instead of deleting a profile."""
    if type(scores) is not list or len(scores) != len(MINUTES):
        raise ValueError("Expected seven horizons")
    previous = MAXIMUM
    for minutes, y in zip(MINUTES, scores, strict=True):
        if not isinstance(y, dict) or set(y) != set(COUNTS + TOTALS):
            raise ValueError("Unexpected fields")
        if any(type(y[k]) is not int for k in COUNTS) or y["minutes"] != minutes:
            raise ValueError("Invalid count or horizon")
        n = y["observations"]
        if not 1 <= n <= previous:
            raise ValueError("Impossible number of valid feedback intervals")
        previous = n
        for key in ("baseline", "adjusted"):
            misses, error = y[key + "Over20"], y[key + "Absolute"]
            if (not 0 <= misses <= n or type(error) not in (int, float)
                    or not math.isfinite(error) or error < 20 * misses):
                raise ValueError("Inconsistent error sum or count")
    return scores


def needed():
    return [c for c in cases("validation", ARMS) if c.policy == "fixed"]


def observe(binary, case: Case, expected):
    completed = subprocess.run(
        [binary, "forecast-diagnostic", case.arm, str(case.subject), case.scenario],
        capture_output=True, timeout=120, env={**os.environ, "TZ": "Europe/Berlin"}, check=True)
    if sha256(completed.stdout).hexdigest() != expected:
        raise ValueError(f"{case.key}: score observer altered the raw trajectory")
    return check(json.loads(completed.stderr))


def from_table(table, rows):
    with table.open(newline="") as stream:
        reader = csv.DictReader(stream)
        if tuple(reader.fieldnames) != FIELDS:
            raise ValueError("Unexpected schema")
        results = {}
        for case in needed():
            current = []
            for _ in MINUTES:
                item = next(reader, None)
                if (not item or None in item or item["arm"] != case.arm or item["subject"] != str(case.subject)
                        or item["scenario"] != case.scenario or item["sha256"] != rows[case]["sha256"]):
                    raise ValueError(f"Unpaired feedback table at {case.key}")
                current.append({**{k: int(item[k]) for k in COUNTS}, **{k: float(item[k]) for k in TOTALS}})
            results[case] = check(current)
        if next(reader, None) is not None:
            raise ValueError("Unexpected rows at end of feedback table")
    return results


def summarize(results):
    groups = {}
    if results.keys() != set(needed()):
        raise ValueError("Expected complete feedback for both arms")
    for case in needed():
        for row in check(results[case]):
            groups.setdefault((case.arm, case.scenario, row["minutes"]), []).append(
                Pair(case.subject, case.seed, row, row))
    summary = []
    for (arm, scenario, horizon), pairs in groups.items():
        data = [p.left for p in pairs]
        counts = [d["observations"] for d in data]
        if len(pairs) != 8 or len({p.subject for p in pairs}) != 8:
            raise ValueError("Unbalanced diagnostic cohort")
        for metric, field, scale in (("mae_mg_dl", "Absolute", 1), ("over20_pct", "Over20", 100)):
            def means(name):
                return [scale * d[name + field] / d["observations"] for d in data]
            stats = estimate(pairs, means("adjusted"), means("baseline"))
            summary.append({
                "arm": arm, "scenario": scenario, "minutes": horizon, "metric": metric,
                "profiles": len(pairs), "observations": sum(counts), "min_n": min(counts), "max_n": max(counts),
                "available_pct": 100 * sum(counts) / (MAXIMUM * len(pairs)), **stats,
            })
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, default=PRODUCT)
    parser.add_argument("--data", type=Path, default=RESULTS)
    parser.add_argument("--output", type=Path, default=RESULTS / "TA04")
    parser.add_argument("--tables-only", action="store_true", help="Recompute from the archived counters alone")
    args = parser.parse_args()
    base = dataset("validation", "combined", args.data)
    args.output.mkdir(parents=True, exist_ok=True)
    name = "validation-feedback.csv"
    table = args.data / "TA04" / name
    if not args.tables_only:
        table = args.output / name
        raw = []
        digest = sha256(args.binary.read_bytes()).hexdigest()
        for case in needed():
            expected = base[case]["sha256"]
            scores = observe(args.binary, case, expected)
            raw.extend({"arm": case.arm, "subject": case.subject, "scenario": case.scenario,
                        "sha256": expected, **{k: row[k] for k in COUNTS + TOTALS}} for row in scores)
        if sha256(args.binary.read_bytes()).hexdigest() != digest:
            raise ValueError("Program changed during diagnostic rerun")
        write_summary(table, raw)
        print(f"{len(needed())} byte-identical trajectories | {len(raw)} feedback rows | {digest}")
    results = from_table(table, base)
    summary = summarize(results)
    write_summary(args.output / "validation-errors.csv", summary)
    print(f"{len(summary)} paired error summaries; left = adjusted, right = baseline")


if __name__ == "__main__":
    main()
