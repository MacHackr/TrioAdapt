"""Describe the timing of low glucose and simulated rescues after earlier meal announcements."""
import argparse
from collections import defaultdict
from dataclasses import replace
import gzip
from hashlib import sha256
from pathlib import Path

from analyze import RESULTS, dataset
from campaign import BUILD, cases, write_summary
from inference import count_at
from metrics import HOUR, LENGTH, START, parse

DIRECTORY = {"primary": "confirm", "transfer": "transfer", "validation": "validation"}
WINDOWS = ("5-60", "65-180", "185-300", ">300")
N = LENGTH - START
ZONES = ("tir", "tbr70", "tbr54", "tar180")
METRICS = (*ZONES, *("plasma_" + z for z in ZONES))
COUNTS = ("ticks", *METRICS, "rescues")


def load_trace(cache, plan, case, expected):
    folder = DIRECTORY[plan]
    if plan == "transfer" and case.arm == "trio":
        folder = "transfer-reference"
    if case.arm == "combined" and plan != "validation":
        folder = "retrospective"
    raw = gzip.decompress((cache / folder / "traces" / (case.key + ".csv.gz")).read_bytes())
    if sha256(raw).hexdigest() != expected["sha256"]:
        raise ValueError(f"{case.key}: raw evidence differs from the original study")
    return parse(raw)


def window(lag):
    if lag is None or lag > 5 * HOUR:
        return WINDOWS[3]
    if lag <= 0:
        raise ValueError("An announcement must strictly precede the observation")
    return WINDOWS[0 if lag <= HOUR else 1 if lag <= 3 * HOUR else 2]


def partition(rows):
    counts = {name: dict.fromkeys(COUNTS, 0) for name in WINDOWS}
    last = None
    for t, row in enumerate(rows):
        if t >= START:
            if row["cgm"] is None:
                raise ValueError("Missing CGM in a nominal fixed-profile case")
            cell = counts[window(None if last is None else t - last)]
            cell["ticks"] += 1
            cell["rescues"] += row["rescue"] > 0
            for prefix, g in (("", row["cgm"]), ("plasma_", row["plasma"])):
                cell[prefix + "tir"] += 70 <= g <= 180
                cell[prefix + "tbr70"] += g < 70
                cell[prefix + "tbr54"] += g < 54
                cell[prefix + "tar180"] += g > 180
        if row["reported"] > 0:
            last = t
    return counts


def verify(parts, original):
    if tuple(parts) != WINDOWS:
        raise ValueError("Non-exhaustive time windows")
    totals = {key: sum(cell[key] for cell in parts.values()) for key in COUNTS}
    for key in METRICS:
        if totals[key] != count_at(original[key], N):
            raise ValueError(f"Disagreement in {key}")
    if totals["ticks"] != N or totals["rescues"] != original["rescues"]:
        raise ValueError("Disagreement in duration or rescues")
    for cell in parts.values():
        for prefix in ("", "plasma_"):
            a, b, c, d = (cell[prefix + key] for key in ZONES)
            if a + b + d != cell["ticks"] or not 0 <= c <= b:
                raise ValueError("Time partition inconsistent")


def collect(plan, trio=False, cache=BUILD, root=RESULTS):
    existing = dataset(plan, "trio" if trio else "combined", root)
    output = []
    windows = {}
    for case in cases(plan, ("trio",) if trio else ("adapt", "combined")):
        if case.policy != "fixed":
            continue
        reference = existing[case]
        if reference["stimuli"] != existing[replace(case, arm="adapt")]["stimuli"]:
            raise ValueError(f"{case.key}: unpaired exposures")
        rows = load_trace(cache, plan, case, reference)
        counts = partition(rows)
        verify(counts, reference)
        identifier = (case.subject, case.seed, case.scenario)
        times = tuple(cell["ticks"] for cell in counts.values())
        if windows.setdefault(identifier, times) != times:
            raise ValueError("Different exposures between arms")
        for w, cell in counts.items():
            output.append(dict(plan=plan, arm=case.arm, scenario=case.scenario, subject=case.subject,
                               seed=case.seed, sha256=reference["sha256"], minutes=w, **cell))
    return output


def percent(numerator, denominator):
    return 100 * numerator / denominator if denominator else None


def summarize(rows):
    groups = defaultdict(list)
    for row in rows:
        groups[(row["plan"], row["arm"], row["scenario"])].append(row)
    summary = []
    for (plan, arm, scenario), group in groups.items():
        total = {k: sum(row[k] for row in group) for k in COUNTS}
        labels = {(r["subject"], r["seed"]) for r in group}
        if total["ticks"] != N * len(labels):
            raise ValueError("Incomplete exposure")
        for w in WINDOWS:
            members = [r for r in group if r["minutes"] == w]
            if len(members) != len(labels) or {(r["subject"], r["seed"]) for r in members} != labels:
                raise ValueError("Mismatched or missing case within window")
            cell = {k: sum(r[k] for r in members) for k in COUNTS}
            within = {k + "_pct": percent(cell[k], cell["ticks"]) for k in METRICS}
            shares = {k + "_share": percent(cell[k], total[k]) for k in COUNTS}
            summary.append(dict(plan=plan, arm=arm, scenario=scenario, minutes=w, cases=len(members),
                                **cell, **within, **shares))
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trio", action="store_true", help="Only the complete TA-01/03/04 reference cases")
    parser.add_argument("--cache", type=Path, default=BUILD)
    parser.add_argument("--data", type=Path, default=RESULTS)
    parser.add_argument("--output", type=Path, default=RESULTS/"TA06")
    parser.add_argument("--plans", nargs="+", choices=DIRECTORY, default=tuple(DIRECTORY))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    for plan in args.plans:
        raw = collect(plan, args.trio, args.cache, args.data)
        summary = summarize(raw)
        name = f"meal-{plan}-" + ("trio" if args.trio else "predictive")
        write_summary(args.output / (name + ".csv"), raw)
        write_summary(args.output / (name + "-windows.csv"), summary)
        print(f"{plan}: {len(raw) // len(WINDOWS)} traces, {len(summary)} windows", flush=True)


if __name__ == "__main__":
    main()
