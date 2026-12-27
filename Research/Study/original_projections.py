"""Recreate display packs, meal windows and review records from the published Trio exports.

The archive is the only source of full trajectories. The temporary cache is private to
one verification and is never handed to a controller. No release writer is called.
"""
from __future__ import annotations

import argparse
import gzip
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import app_data
import app_plasma
import cadence_events
import meal_timing
from campaign import cases
from fork_runner import table
from metrics import parse
from original_archive import CACHES, RESULTS, recover
from regime_reference import SUBSETS, recovery

# These are the seven families shipped for the native display. Other reference
# configurations have summary tables and raw exports but no native display packs.
PLANS = ("primary", "transfer", "validation", "coordination", "offset", "stress", "cadence")
POST = ("primary", "transfer", "validation", "coordination", "stress")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def identical(file, data):
    require(file.is_file() and not file.is_symlink() and file.read_bytes() == data,
            f"Archived projection differs from the original exports: {file}")


def select(request):
    if request == ["all"]:
        require(set(PLANS) == set(app_data.FAMILIES), "Incomplete iPhone plan inventory")
        return PLANS
    require(request and len(request) == len(set(request)) and set(request) <= set(PLANS),
            "Use distinct display families or all")
    # The spaced control depends on the matched daily control in TA-04.
    return tuple(p for p in PLANS if p in request or (p == "validation" and "cadence" in request))


def native(plan, cache, index):
    require(index, f"Empty reference index for {plan}")
    code = app_data.FAMILIES[plan][0]
    profiles = sorted({(c.subject, c.seed) for c in index})
    keys = set()
    for subject, seed in profiles:
        name = f"{code}-{subject}-{seed}"
        payload = app_data.archive(cache, plan, subject, seed, index)
        identical(app_data.DESTINATION/(name+".json"), payload)
        # pack checks the sensor first, then regenerates and compares the model zones.
        _, zones, sensors = app_plasma.pack(plan, subject, seed, index, raw_cache=cache, write=False)
        require(set(zones) == {name+"-zones.json"} and set(sensors) == {name+".json"},
                "Unexpected paired resource identities")
        group = set(app_data.block(plan, subject, seed).values())
        require(group and not keys.intersection(group), "Empty or repeated display blocks")
        keys.update(group)
    require(keys == set(index), "Incomplete reference coverage of the native projections")
    return len(profiles)


def post_pulse(plan, cache, index):
    records = []
    for case in cases(plan, ("trio",)):
        if case.scenario not in SUBSETS:
            continue
        data = gzip.decompress((cache/"traces"/(case.key+".csv.gz")).read_bytes())
        digest = sha256(data).hexdigest()
        require(index[case]["sha256"] == digest, f"Unexpected trajectory for {case.key}")
        records.append({**recovery(case, parse(data)), "sha256": digest})
    require(records, "Expected post-pulse windows")
    identical(RESULTS/"TA10"/"Comparisons"/(plan+"-trio-recovery.csv"), table(records))
    return len(records)


def meals(plan, folder):
    records = meal_timing.collect(plan, trio=True, cache=folder)
    prefix = "meal-"+plan+"-trio"
    identical(RESULTS/"TA06"/(prefix+".csv"), table(records))
    identical(RESULTS/"TA06"/(prefix+"-windows.csv"), table(meal_timing.summarize(records)))
    return len(records)//len(meal_timing.WINDOWS)


def missed(folder):
    events = cadence_events.collect("cadence", reference=True, cache=folder)
    identical(RESULTS/"TA05/cadence-trio-events.csv", table(events))
    identical(RESULTS/"TA05/cadence-trio-missed.csv", table(cadence_events.summarize(events)))
    return len(events)


def audit(request):
    plans = select(request)
    total = packs = periods = meal_cases = reviews = 0
    with TemporaryDirectory(prefix="TrioAdapt-exports-") as directory:
        root = Path(directory)
        for plan in plans:
            index, full = app_data.indexes(plan)
            require(full, f"Incomplete series: {plan}")
            series = plan+"-trio"
            cache = root/CACHES[series]
            receipt = recover(series, cache/"traces")
            require(receipt["traces"] == len(index), f"Unexpected case count: {plan}")
            n = native(plan, cache, index)
            packs += n
            total += len(index)
            if plan in POST:
                periods += post_pulse(plan, cache, index)
            if plan in meal_timing.DIRECTORY:
                meal_cases += meals(plan, root)
            if plan == "cadence":
                reviews += missed(root)
            print(f"{plan}: {len(index)} original exports, {n} sensor/model pairs", flush=True)
    if plans == PLANS:
        require((total, packs, periods, meal_cases, reviews) == (1016, 96, 288, 280, 200),
                "Incomplete original projection inventory")
    print(f"Verified {total} cases, {packs} paired packs, {periods} recovery windows, "
          f"{meal_cases} meal histories, {reviews} review opportunities.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plans", nargs="+", choices=(*PLANS, "all"))
    audit(parser.parse_args().plans)
