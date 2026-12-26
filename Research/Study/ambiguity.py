"""TA-06a: independently check the bounded additional measurement error and summarize all paired worlds."""
import argparse
from collections import defaultdict
import csv
from hashlib import sha256
import json
import math
import os
from pathlib import Path
from statistics import median
import subprocess

from analyze import RESULTS, dataset
from campaign import PRODUCT, cases, write_summary
from metrics import DAY, HOUR, START, parse

PLANS = ("primary", "transfer", "validation")
ARMS = ("adapt", "combined")
PAIRS = {
    "stable": (("up", 0), ("down", 0), ("rampUp", 0), ("rampDown", 0), ("briefUp", 0), ("briefDown", 0)),
    "up": (("down", 0), ("pulseUp", DAY)),
    "down": (("pulseDown", DAY),)
}
BOUNDS = (5, 10, 20, 30)
WINDOW = 72 * HOUR
EXAMPLES = {(3, 4101), (106, 8102), (208, 9101)}
FLOATS = ("firstPlasma", "secondPlasma", "firstInterstitial", "secondInterstitial", "noise", "difference")
KEYS = ("plan", "arm", "subject", "seed", "source", "alternative", "bound")


def sources(plan):
    return [c for c in cases(plan, ARMS) if c.policy == "fixed" and c.scenario in PAIRS]


def quantize(x):
    # Swift's toNearestOrAwayFromZero on the positive part of the bounded domain.
    return max(39, min(400, int(math.modf(x)[1]) + int(math.modf(x)[0] >= .5)))


def violation(bias, last, bound):
    amplitude = abs(bias) > bound
    slope = abs(bias - last) > bound / 10
    if amplitude and slope:
        return "both"
    return "amplitude" if amplitude else "slope" if slope else None


def audit_evidence(proof, alternative, onset, base):
    if (set(proof) != {"alternative", "start", "evidenceTicks", "points"}
            or proof["alternative"] != alternative or proof["start"] != START + onset):
        raise ValueError("Unexpected alternative or start")
    n, points = proof["evidenceTicks"], proof["points"]
    if type(n) is not int or not 1 <= n <= WINDOW or len(points) != n + int(n < WINDOW):
        raise ValueError("Missing or extra boundary observations")
    last = 0.
    for i, point in enumerate(points):
        row = base[START + onset + i]
        if (set(point) != {"step", "observed", "natural", *FLOATS} or point["step"] != i
                or any(type(point[k]) not in (int, float) or not math.isfinite(point[k]) for k in FLOATS)
                or any(type(point[k]) is not int for k in ("observed", "natural", "step"))):
            raise ValueError("Missing, nonfinite or unordered evidence")
        a, b = point["firstInterstitial"], point["secondInterstitial"]
        e, noise = point["difference"], point["noise"]
        if min(a, b, point["firstPlasma"], point["secondPlasma"]) <= 0:
            raise ValueError("Invalid model state")
        if (point["firstPlasma"] != row["plasma"] or noise != row["noise"] or point["observed"] != row["cgm"]
                or (i == 0 and (e != 0 or point["firstPlasma"] != point["secondPlasma"]))):
            raise ValueError("Not the archived world or onset state")
        if (e != a - b or quantize(a + noise) != row["cgm"] or quantize(b + (noise + e)) != row["cgm"]
                or quantize(b + noise) != point["natural"]):
            raise ValueError("Constructed measurements not equal")
        if bool(violation(e, last, max(BOUNDS))) != (i == n):
            raise ValueError("The first excluded point is inconsistent")
        last = e
    return points


def measure(points, bound):
    last, stop, cause = 0., WINDOW, "censored"
    for point in points:
        bias = point["difference"]
        if reason := violation(bias, last, bound):
            stop, cause = point["step"], reason
            break
        last = bias
    if not 1 <= stop <= len(points):
        raise ValueError("Missing observation before a boundary")
    kept = points[:stop]
    natural = next((p["step"] for p in kept if p["observed"] != p["natural"]), None)
    def unseen(threshold):
        return sum(p["secondPlasma"] < threshold and min(p["firstPlasma"], p["observed"]) >= 70 for p in kept)
    def difference(tick):
        if tick >= stop:
            return None
        return kept[tick]["secondPlasma"] - kept[tick]["firstPlasma"]
    return dict(bound=bound, slope=bound / 10, ticks=stop, minutes=5 * stop, stop=cause,
                censored=int(stop == WINDOW), natural_min=None if natural is None else natural * 5,
                plasma_delta_60=difference(HOUR), plasma_delta_360=difference(6 * HOUR),
                hidden70_ticks=unseen(70), hidden54_ticks=unseen(54),
                maximum_abs_plasma=max(abs(p["secondPlasma"] - p["firstPlasma"]) for p in kept),
                maximum_abs_offset=max(abs(p["difference"]) for p in kept))


def run(binary, plan, case, expected):
    completed = subprocess.run(
        [binary, "ambiguity", case.arm, str(case.subject), str(case.seed), case.scenario],
        capture_output=True, timeout=120, env={**os.environ, "TZ": "Europe/Berlin"}, check=True)
    if sha256(completed.stdout).hexdigest() != expected:
        raise ValueError(f"{case.key}: ordinary trajectory differs from archive")
    base = parse(completed.stdout)
    proofs = json.loads(completed.stderr)
    results, examples = [], []
    for proof, (second, onset) in zip(proofs, PAIRS[case.scenario], strict=True):
        points = audit_evidence(proof, second, onset, base)
        header = dict(plan=plan, arm=case.arm, subject=case.subject, seed=case.seed, source=case.scenario, alternative=second)
        for bound in BOUNDS:
            results.append({**header, **measure(points, bound), "source_sha256": expected,
                            "evidence_sha256": sha256(completed.stderr).hexdigest()})
        if (case.arm == "combined" and case.scenario == "stable" and second == "down"
                and (case.subject, case.seed) in EXAMPLES):
            for point in points:
                examples.append({**header, "minutes": point["step"] * 5, "eligible_30": int(point["step"] < proof["evidenceTicks"]),
                                 **{k: point[k] for k in ("observed", "natural", *FLOATS)}})
    return results, examples


def checked_table(table, root=RESULTS):
    groups = defaultdict(list)
    with table.open(newline="") as stream:
        rows = csv.DictReader(stream)
        for plan in PLANS:
            original = dataset(plan, "combined", root)
            for case in sources(plan):
                proof = None
                for other, _ in PAIRS[case.scenario]:
                    last = 0
                    for bound in BOUNDS:
                        item = next(rows, None)
                        expected = (plan, case.arm, str(case.subject), str(case.seed), case.scenario, other, str(bound))
                        if item is None or tuple(item[k] for k in KEYS) != expected or None in item:
                            raise ValueError(f"{case.key}: missing or unordered pair")
                        if proof is None:
                            proof = item["evidence_sha256"]
                        if (item["source_sha256"] != original[case]["sha256"] or len(proof) != 64
                                or any(c not in "0123456789abcdef" for c in proof)
                                or proof != item["evidence_sha256"]):
                            raise ValueError("Inconsistent source or comparison hash")
                        ticks = int(item["ticks"])
                        low, very = int(item["hidden70_ticks"]), int(item["hidden54_ticks"])
                        if (not max(1, last) <= ticks <= WINDOW or ticks * 5 != int(item["minutes"])
                                or int(item["censored"]) != int(ticks == WINDOW)
                                or (item["stop"] == "censored") != (ticks == WINDOW)
                                or item["stop"] not in ("amplitude", "slope", "both", "censored")
                                or not 0 <= very <= low <= ticks or float(item["slope"]) != bound / 10
                                or not 0 <= float(item["maximum_abs_offset"]) <= bound
                                or not 0 <= float(item["maximum_abs_plasma"]) < math.inf):
                            raise ValueError("Invalid nested boundary or low count")
                        if item["natural_min"] and int(item["natural_min"]) not in range(5, 5 * ticks, 5):
                            raise ValueError("Mismatched natural cut-off")
                        for minutes in (60, 360):
                            delta = item[f"plasma_delta_{minutes}"]
                            if bool(delta) != (minutes < ticks * 5) or (delta and not math.isfinite(float(delta))):
                                raise ValueError("Time point outside the verified prefix")
                        last = ticks
                        groups[plan, case.arm, case.scenario, other, bound].append(item)
        if next(rows, None) is not None:
            raise ValueError("Extra study cases")
    return groups


def summarize(groups):
    output = []
    for (plan, arm, first, second, bound), group in groups.items():
        durations = [int(x["minutes"]) for x in group]
        natural = [int(x["natural_min"]) for x in group if x["natural_min"]]
        row = dict(plan=plan, arm=arm, source=first, alternative=second, bound=bound, pairs=len(group),
                   profiles=len({x["subject"] for x in group}), censored=sum(int(x["censored"]) for x in group),
                   minimum_min=min(durations), median_min=median(durations), maximum_min=max(durations),
                   total_min=sum(durations), full_1h=sum(t >= 60 for t in durations),
                   full_6h=sum(t >= 360 for t in durations), natural_hits=len(natural),
                   natural_median_min=median(natural) if natural else None,
                   maximum_abs_plasma=max(float(x["maximum_abs_plasma"]) for x in group))
        for boundary in ("amplitude", "slope", "both"):
            row["stop_" + boundary] = sum(x["stop"] == boundary for x in group)
        for limit in (70, 54):
            counts = [int(x[f"hidden{limit}_ticks"]) for x in group]
            row[f"hidden{limit}_pairs"] = sum(n > 0 for n in counts)
            row[f"hidden{limit}_ticks"] = sum(counts)
        for minutes in (60, 360):
            values = [float(x[f"plasma_delta_{minutes}"]) for x in group if x[f"plasma_delta_{minutes}"]]
            row[f"at_{minutes}_pairs"] = len(values)
            row[f"median_delta_{minutes}"] = median(values) if values else None
        output.append(row)
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, default=PRODUCT)
    parser.add_argument("--output", type=Path, default=RESULTS / "TA06")
    parser.add_argument("--tables-only", action="store_true")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    table = RESULTS / "TA06/ambiguity.csv" if args.tables_only else args.output / "ambiguity.csv"
    if not args.tables_only:
        records, examples = [], []
        digest = sha256(args.binary.read_bytes()).hexdigest()
        print("Release under test", digest, flush=True)
        for plan in PLANS:
            inputs = dataset(plan, "combined")
            for i, case in enumerate(sources(plan), 1):
                data, selected = run(args.binary, plan, case, inputs[case]["sha256"])
                records.extend(data)
                examples.extend(selected)
                if i % 16 == 0:
                    print(f"{plan}: {i} source trajectories | {len(records)} cumulative boundaries", flush=True)
        if sha256(args.binary.read_bytes()).hexdigest() != digest or len(records) != 4032:
            raise ValueError("Program changed or incomplete matrix")
        if {(r["subject"], r["seed"]) for r in examples} != EXAMPLES:
            raise ValueError("Example coverage differs")
        write_summary(table, records)
        write_summary(args.output / "ambiguity-examples.csv", examples)
    rows = summarize(checked_table(table))
    write_summary(args.output / "ambiguity-summary.csv", rows)
    print(f"{len(rows)} groups | {sum(r['pairs'] for r in rows)} bounds")


if __name__ == "__main__":
    main()
