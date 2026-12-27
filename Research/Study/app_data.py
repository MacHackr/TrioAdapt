"""Generate and independently audit display-only synthetic reference packs for the Trio iPhone target."""
import argparse
from dataclasses import replace
import gzip
import json
import math
from pathlib import Path
from statistics import median

from analyze import MEAL_ARMS
from campaign import ROOT, BUILD, cases, write_atomic
from checkpoint import FORECAST_RELEASE
from inference import load
from metrics import DAY, HOUR, START, LENGTH, exposure, parse, score, timing

DESTINATION = ROOT / "Trio/Resources/TrioAdapt"
STUDY = ROOT / "Research/Results"
FAMILIES = {
    "validation": ("TA04", FORECAST_RELEASE, BUILD / "validation"),
    "cadence": ("TA05", FORECAST_RELEASE, BUILD / "cadence"),
    "coordination": ("TA07", "8042d9fb17a4b80fc10c981b3ceecfb6018e652d", BUILD / "coordination-reference"),
    "offset": ("TA11", "b1b3de15dc24db874079df4c22db8416c6995e63", BUILD / "offset-reference"),
    "primary": ("TA01", "40664087d1d816cb9a429cbafd20d9551df3af57", BUILD / "confirm"),
    "stress": ("TA01", "7c408bf463f7cc1ee4555cd7ea96012b1351b482", BUILD / "sensitivity-reference/stress"),
    "transfer": ("TA03", "8972ad3096917365c084a48184013cb9dd38374e", BUILD / "transfer-reference"),
}


def indexes(plan):
    folder = STUDY / FAMILIES[plan][0]
    if plan == "offset":
        from offset_runner import ARMS, expected
        predict = ARMS
        adapt = load(folder / "predictors.csv", expected())
    else:
        predict = MEAL_ARMS if plan == "coordination" else ("adapt", "ablation")
        adapt = load(folder / f"{plan}-{'-'.join(predict)}.csv", cases(plan, predict))
    final = folder / f"{plan}-trio.csv"
    partial = final.with_suffix(".partial.csv")
    wanted = cases(plan, ["trio"])
    complete = final.exists()
    if not complete:
        line_count = len(partial.read_text().splitlines()) - 1
        size = len(wanted) // len({item.subject for item in wanted})
        if not 0 < line_count <= len(wanted) or line_count % size:
            raise ValueError("Partial export is not aligned with the complete profile blocks")
        wanted = wanted[:line_count]
    trio = load(final if complete else partial, wanted)
    for case in wanted:
        for arm in predict:
            if trio[case]["stimuli"] != adapt[replace(case, arm=arm)]["stimuli"]:
                raise ValueError(f"{case.key}: unpaired stimulus hash")
    return trio, complete


def project(data, case, expected):
    if case.arm != "trio" or case.option != "nominal":
        raise ValueError("Only synthetic reference cases are allowed")
    summary = score(case, data)
    if summary["stimuli"] != expected["stimuli"] or summary["sha256"] != expected["sha256"]:
        raise ValueError(f"{case.key}: source digest mismatch")
    rows = parse(data)
    assessed = rows[START:]
    return {
        "sha256": summary["sha256"],
        "cgm": [r["cgm"] for r in assessed],
        "factors": [r["factor"] for r in assessed],
        "preFactor": median(r["factor"] for r in rows[START - DAY:START]),
        "edits": [i for i, r in enumerate(assessed) if r["review"] in ("up", "down")],
        "rescueCount": sum(r["rescue"] > 0 for r in assessed),
    }


def check_clock(cgm, case):
    for i, reading in enumerate(cgm):
        gap = case.scenario == "gap" and 5*HOUR <= i % DAY < 9*HOUR
        if (reading is None) != gap or (not gap and (type(reading) is not int or not 39 <= reading <= 400)):
            raise ValueError(f"{case.key}/{i}: invalid sensor value or gap timing")


def audit_record(item, case, expected):
    keys = {"sha256", "cgm", "factors", "preFactor", "edits", "rescueCount"}
    if set(item) != keys or item["sha256"] != expected["sha256"]:
        raise ValueError("Wrong keys or hash for the display pack")
    if len(item["cgm"]) != LENGTH - START or len(item["factors"]) != LENGTH - START:
        raise ValueError("Incomplete trace")
    check_clock(item["cgm"], case)
    if not all(math.isfinite(x) and x > 0 for x in [*item["factors"], item["preFactor"]]):
        raise ValueError("Invalid factor")
    edits = item["edits"]
    allowed = {"spaced": (2 * DAY, 4 * DAY), "standard": range(DAY, 6 * DAY, DAY), "fixed": ()}[case.policy]
    if (edits != sorted(set(edits)) or any(type(x) is not int or x not in allowed for x in edits)
            or any(b - a < 2 * DAY for a, b in zip(edits, edits[1:]))):
        raise ValueError("Invalid review timing")
    fields = {**exposure(item["cgm"]), **timing(case.scenario, item["factors"], item["preFactor"]),
              "edits": len(edits), "rescues": item["rescueCount"]}
    for day in range(6):
        part = exposure(item["cgm"][day * DAY:(day + 1) * DAY])
        for name in ("tir", "tbr70", "tbr54"):
            fields[f"d{day + 1}_{name}"] = part[name]
    if any(value != expected[name] for name, value in fields.items()):
        raise ValueError(f"{case.key}: displayed numbers differ from results")


def block(plan, subject, seed):
    selected = [c for c in cases(plan, ["trio"]) if (c.subject, c.seed) == (subject, seed)]
    if len(selected) != {"cadence": 5, "stress": 16}.get(plan, 10):
        raise ValueError("Invalid virtual profile or seed for this plan")
    return {f"{c.scenario}-{c.policy}": c for c in selected}


def archive(folder, plan, subject, seed, trio):
    group = {"revision": FAMILIES[plan][1], "subject": subject, "seed": seed, "cases": {}}
    for key, case in block(plan, subject, seed).items():
        data = gzip.decompress((folder / "traces" / (case.key + ".csv.gz")).read_bytes())
        group["cases"][key] = project(data, case, trio[case])
    return (json.dumps(group, allow_nan=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def audit(data, plan, subject, seed, trio):
    contents = json.loads(data)
    always = {"revision": FAMILIES[plan][1], "subject": subject, "seed": seed}
    items = contents.pop("cases")
    expected = block(plan, subject, seed)
    if contents != always or items.keys() != expected.keys():
        raise ValueError("Pack and profile do not match")
    for key, case in expected.items():
        audit_record(items[key], case, trio[case])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", choices=FAMILIES, default="primary")
    parser.add_argument("--cache", type=Path)
    parser.add_argument("--destination", type=Path, default=DESTINATION)
    parser.add_argument("--subject", type=int)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--tables-only", action="store_true", help="Audit saved projections without the raw cache")
    args = parser.parse_args()
    name, _, default_cache = FAMILIES[args.plan]
    trio, complete = indexes(args.plan)
    if args.write and args.tables_only:
        parser.error("Writing requires verified raw trajectories")
    if not complete and not args.tables_only and args.subject is None:
        parser.error("Bulk export requires the completed reference summary.")
    if args.write:
        args.destination.mkdir(parents=True, exist_ok=True)
    ids = sorted({(x.subject, x.seed) for x in trio
                  if (args.subject is None or x.subject == args.subject) and (args.seed is None or x.seed == args.seed)})
    if not ids:
        parser.error("No verified results for the selected profile and seed")
    for subject, seed in ids:
        out = args.destination / f"{name}-{subject}-{seed}.json"
        if not args.tables_only:
            data = archive(args.cache or default_cache, args.plan, subject, seed, trio)
            audit(data, args.plan, subject, seed, trio)
            if args.write:
                write_atomic(out, data)
            if data != out.read_bytes():
                raise SystemExit(f"{out.name} differs from source data")
        audit(out.read_bytes(), args.plan, subject, seed, trio)
        print(f"{out.name} verified, {len(block(args.plan, subject, seed))} synthetic readouts.")


if __name__ == "__main__":
    main()
