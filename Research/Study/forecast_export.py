"""Rescore and archive complete predictive trials of TA-04/05, apart from the slow oref reference."""
import argparse
from dataclasses import asdict, replace
import gzip
import hashlib
import json
from pathlib import Path

from analyze import FORECAST_ARMS, MAIN_PLANS, RESULTS, dataset
from campaign import BUILD, CADENCE, cases, write_atomic, write_summary
from checkpoint import FORECAST_BINARY
from inference import grouped, load
from metrics import score

PRIOR = ("adapt", "ablation")
PLANS = (*MAIN_PLANS, *CADENCE)


def layout(plan):
    """The older pairs were locked earlier. Do not write to their directories."""
    if plan in CADENCE:
        return "TA05", "cadence", (PRIOR, ("combined",))
    if plan == "validation":
        return "TA04", "validation", (PRIOR, FORECAST_ARMS)
    if plan in MAIN_PLANS:
        return "TA04", "retrospective", (FORECAST_ARMS,)
    raise ValueError(f"Unknown forecast plan {plan}")


def check_run(work: Path, plan, arms):
    label = "-".join((plan, *arms))
    manifest = json.loads((work / f"{label}.json").read_bytes())
    if (hashlib.sha256((work / "trio-study").read_bytes()).hexdigest() != FORECAST_BINARY
            or manifest["binary_sha256"] != FORECAST_BINARY):
        raise ValueError("This archive requires the frozen TA-04/05 binary")
    planned = cases(plan, arms)
    if (manifest["plan"] != plan or manifest["tz"] != "Europe/Berlin"
            or manifest["cases"] != [asdict(c) for c in planned]):
        raise ValueError("Manifest differs from the locked matrix")
    if json.loads((work / f"{label}-failures.json").read_bytes()) != []:
        raise ValueError("Incomplete campaign or failed simulation")
    table = work / f"{label}.csv"
    rows = load(table, planned)
    reevaluated = []
    for case in planned:
        data = gzip.decompress((work / "traces" / (case.key + ".csv.gz")).read_bytes())
        if hashlib.sha256(data).hexdigest() != rows[case]["sha256"]:
            raise ValueError(f"{case.key}: raw trajectory digest mismatch")
        reevaluated.append(score(case, data))
    rescored = work / f"{label}.rescored.csv"
    write_summary(rescored, reevaluated)
    if table.read_bytes() != rescored.read_bytes():
        raise ValueError(f"{label}: independent scoring disagrees with table")
    return table, rows


def match(plan, rows, daily=None):
    """Require every new arm to share its stimulus sequence with the corresponding earlier arm."""
    arms = sorted({c.arm for c in rows})
    for arm in arms:
        if arm != "adapt":
            grouped(plan, rows, arm, "adapt")
    if plan in CADENCE:
        for case in cases(plan, arms):
            other = replace(case, policy="standard")
            if any(rows[case][k] != daily[other][k] for k in ("stimuli", "coverage")):
                raise ValueError(f"{case.key}: evidence varies between review policies")


def publish(work, plan, root=RESULTS):
    target, _, blocks = layout(plan)
    rows = {} if PRIOR in blocks else dataset(plan, "ablation", root)
    pending = {}
    for arms in blocks:
        table, fresh = check_run(work, plan, arms)
        rows.update(fresh)
        pending[root / target / table.name] = table.read_bytes()
    daily = dataset(CADENCE[plan], "combined", root) if plan in CADENCE else None
    match(plan, rows, daily)
    for path, data in pending.items():
        if path.exists() and path.read_bytes() != data:
            raise ValueError(f"Refusing to overwrite {path}")
    for path, data in pending.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            write_atomic(path, data)
        print(f"{path.name} | {len(data.splitlines()) - 1} verified | {hashlib.sha256(data).hexdigest()}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=PLANS)
    parser.add_argument("--cache", type=Path)
    args = parser.parse_args()
    publish(args.cache or BUILD / layout(args.plan)[1], args.plan)


if __name__ == "__main__":
    main()
