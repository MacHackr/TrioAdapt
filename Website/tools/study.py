"""Small, uncompressed study tables for the interactive German report."""
from __future__ import annotations

import argparse
from collections import defaultdict
import json
from math import isclose

from files import RESULTS, SCENARIOS, POLICIES, deliver, number, read, require, rows, sha

ANALYSIS = RESULTS / "Analysis"
METRICS = ("tir", "tbr70", "tbr54", "tar180", "plasma_tir", "plasma_tbr70", "plasma_tbr54", "edits",
           "rescues", "episodes70", "episodes54", "longest_low_min",
           *[f"d{d}_{metric}" for d in range(1, 7) for metric in ("tir", "tbr70", "tbr54")])
VALUES = ("left", "right", "difference", "lo", "hi", "lower", "equal", "higher")


def comparison(file="primary-vs-trio"):
    meta = json.loads(read(ANALYSIS / (file+".json")))
    return checked_comparison(meta, rows(ANALYSIS / (file+".csv")), "primary", "adapt", "trio", 8, 32)


def checked_comparison(meta, data, plan, left, right, subjects, pairs, selected=METRICS):
    require((meta["plan"], meta["left"], meta["right"]) == (plan,left,right), "Different comparison")
    result, checks = {}, {}
    for item in meta["gate"]["checks"]:
        category = (item["scenario"], item["policy"], item["metric"])
        require(category not in checks, "Duplicated criterion")
        checks[category] = item
    require(len(checks) == 14, "Incomplete permanent comparison")
    for row in data:
        scenario, policy, metric = [row[k] for k in ("scenario", "policy", "metric")]
        if metric not in selected:
            continue
        key = scenario+"-"+policy
        stats = {k: number(row[k]) for k in VALUES}
        require(row["plan"] == plan and row["option"] == "nominal" and row["n_pairs"] == str(pairs)
                and row["n_subjects"] == str(subjects) and row["left_arm"] == left and row["right_arm"] == right,
                "Changed comparison")
        require(stats["lower"]+stats["equal"]+stats["higher"] == pairs, "Unpaired sample")
        require(isclose(stats["left"]-stats["right"], stats["difference"], abs_tol=1e-10), "Wrong direction")
        item = checks.get((scenario, policy, metric))
        if item:
            require(all(item[k] == stats[k] for k in ("difference", "lo", "hi")), "Criterion disagrees with table")
            stats.update(point=item["point_pass"], interval=item["interval"])
        group = result.setdefault(key, {})
        require(metric not in group, "Repeated entry")
        group[metric] = stats
    require(set(result) == {s+"-"+p for s in SCENARIOS for p in POLICIES}, "Missing scenario")
    require(all(set(group) == set(selected) for group in result.values()), "Missing metric")
    tested = [m for group in result.values() for m in group.values() if "point" in m]
    require(len(tested) == 14 and all(i["point"] for i in tested) == meta["gate"]["point_pass"]
            and all(i["interval"] == "meets" for i in tested) == meta["gate"]["interval_pass"],
            "Incomplete success criteria")
    return result


def clocks():
    data = {}
    for entry in rows(RESULTS / "TA24/primary-groups.csv"):
        key = entry["scenario"]+"-"+entry["policy"]
        group = data.setdefault(key, {})
        name = entry["signal"]+entry["day"]
        require(entry["pairs"] == "32" and entry["missing_min"] == "0" and name not in group, "Incomplete clock")
        matrix = [int(entry[f"m{i}{j}_min"])/32 for i in range(4) for j in range(4)]
        require(sum(matrix) == (8640 if entry["day"] == "0" else 1440), "Minutes do not add up")
        group[name] = matrix
    require(len(data) == 10 and all(len(g) == 14 for g in data.values()), "Missing clock")
    return data


def speed(plan="primary"):
    responses = defaultdict(dict)
    n = {"primary": 32, "transfer": 16}[plan]
    evidence = json.loads(read(RESULTS / f"TA27/{plan}.json"))
    clocks = RESULTS / f"TA27/{plan}-clocks.csv"
    require(evidence["outputs"][clocks.name] == sha(read(clocks)), "Unverified persistence table")
    persisted = {}
    for row in rows(clocks):
        if row["scenario"] in ("up", "down"):
            key = row["arm"], row["scenario"], row["subject"], row["seed"]
            require(key not in persisted and row["scenario"] == row["direction"], "Duplicate factor")
            persisted[key] = row
    for source, arm in (("controllers", "adapt"), ("trio", "trio")):
        path = f"TA16/{plan}-{source}-signals.csv"
        require(evidence["inputs"][path] == sha(read(RESULTS / path)), "Different threshold table")
        for entry in rows(RESULTS / path):
            if entry["policy"] != "fixed" or entry["scenario"] not in ("up", "down") or entry["arm"] != arm:
                continue
            key = f'{int(entry["subject"]):03}/{entry["seed"]}'
            pair = responses[entry["scenario"]].setdefault(key, {})
            tick = int(entry["response_tick"]) if entry["response_tick"] else None
            accessible = bool(int(entry["accessible"]))
            require(arm == "trio" or accessible, "Revisit the threshold description for this cohort")
            require(arm not in pair and (tick is None or accessible and 72 <= tick <= 1728), "Implausible signal")
            require(int(entry["by24"]) == int(tick is not None and tick <= 288), "Clock does not agree")
            row = persisted.pop((arm, entry["scenario"], entry["subject"], entry["seed"]))
            held = int(row["permanent_tick"]) if row["permanent_tick"] else None
            require(row["first_tick"] == entry["response_tick"] and row["stimuli"] == entry["stimuli"]
                    and (held is None or tick is not None and tick <= held <= 1728)
                    and (held is not None) == bool(int(row["last"])), "Inconsistent persistence clock")
            for h in (24, 48):
                require(int(row[f"holds{h}toEnd"]) == int(held is not None and held <= h*12),
                        "Disagreeing sustained response")
            pair[arm] = [tick, accessible, held]
    require(set(responses) == {"up", "down"} and responses["up"].keys() == responses["down"].keys()
            and len(responses["up"]) == n and not persisted
            and all(len(p) == 2 for d in responses.values() for p in d.values()),
            "Not the two requested complete groups")
    return responses


def reviews():
    data = defaultdict(dict)
    for item in rows(RESULTS / "TA18/Analysis/primary-trio-comparisons.csv"):
        if item["arm"] != "adapt" or item["against"] != "trio":
            continue
        lead, scenario = int(item["lead"]), item["scenario"]
        group = data[lead]
        require(scenario in (*SCENARIOS, "all") and scenario not in group
                and int(item["daily"]) == (800 if scenario == "all" else 160), "Invalid schedule")
        group[scenario] = [number(item[k]) for k in ("candidate", "reference", "edits", "referenceEdits")]
    require(set(data) == {0, 5, 10, 15, 30, 60, 120, 140, 360}, "Changed review horizons")
    for group in data.values():
        require(set(group) == {*SCENARIOS, "all"} and all(v[2:] == data[0][s][2:] for s, v in group.items()),
                "Incomplete schedule or altered decisions")
        require(group["all"] == [sum(group[s][i] for s in SCENARIOS) for i in range(4)],
                "The full timetable disagrees with the five component schedules")
    return data


def learning():
    data = defaultdict(lambda: defaultdict(int))
    for label, file, arm in (("on", "primary-adapt-ablation", "adapt"),
                              ("off", "primary-adapt-ablation", "ablation"), ("trio", "primary-trio", "trio")):
        keys = set()
        for item in rows(RESULTS / f"TA01/{file}.csv"):
            if item["arm"] != arm or item["policy"] != "standard":
                continue
            key = item["scenario"], item["subject"], item["seed"]
            require(key not in keys, "Not unique")
            keys.add(key)
            data[item["scenario"]][label] += int(item["edits"])
        require(len(keys) == 160, "Incomplete daily data")
    return data


def build():
    study = comparison()
    times, edits, offers = clocks(), learning(), reviews()
    for scenario in SCENARIOS:
        daily = study[scenario+"-standard"]["edits"]
        require(edits[scenario]["on"] == 32*daily["left"] and edits[scenario]["trio"] == 32*daily["right"],
                "Inconsistent count")
        for policy in POLICIES:
            key = scenario+"-"+policy
            m = times[key]["sensor0"]
            require(isclose((sum(m[2::4])-sum(m[8:12]))/86.4, study[key]["tir"]["difference"], abs_tol=1e-10),
                    "Time budget disagrees with primary outcome")
    return dict(results=study, clocks=times, responses=speed(), secondResponses=speed("transfer"),
                edits=edits, reviews=offers,
                comparison=sha(read(ANALYSIS/"primary-vs-trio.csv")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    deliver("study.js", "TrioReport", build(), write=parser.parse_args().write)
