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


def diagnostic():
    """Two post-event windows. Every row is retrospective, never a candidate controller."""
    data = {}
    arms = ("control", "reset", "trio")
    metrics = ("target", "low70", "low54", "high", "model_target", "model_low70", "model_low54", "model_high",
               "rescues")
    for plan, size in (("primary", 32), ("transfer", 16)):
        folder = RESULTS/"TA28"
        receipt = json.loads(read(folder/(plan+".json")))
        def checked(label):
            name = f"{plan}-{label}.csv"
            require(sha(read(folder/name)) == receipt["outputs"][name], "Different diagnostic data")
            return rows(folder/name)
        grid = {}
        for row in checked("branches"):
            key = f'{int(row["subject"]):03}/{int(row["seed"])}'
            event, window, slot = row["scenario"], int(row["days"]), arms.index(row["branch"])
            require(row["plan"] == plan and window in (1, 5) and event in ("pulseDown", "pulseUp", "stable"),
                    "Unplanned return")
            values = [int(row[k]) for k in metrics]
            for start in (0, 4):
                target, low, deep, high = values[start:start+4]
                require(min(values) >= 0 and deep <= low and target+low+high == window*1440
                        and all(x % 5 == 0 for x in (target, low, deep, high)), "Wrong diagnostic minutes")
            dest = grid.setdefault(key, {}).setdefault(event, [[None]*3, [None]*3])[window == 5]
            require(dest[slot] is None, "Duplicate branch")
            dest[slot] = values
        require(len(grid) == size and all(len(g) == 3 and all(all(s) for w in g.values() for s in w)
                                          for g in grid.values()), "Missing diagnostic group")
        # Compare every output column and both references with the published mean and sign counts.
        used = set()
        for row in checked("groups"):
            if row["versus"] == "adjusted" or row["metric"] == "distance":
                continue
            ref, event = arms.index(row["versus"]), row["scenario"]
            duration, column = int(row["days"]) == 5, metrics.index(row["metric"])
            signature = event, duration, ref, column
            require(signature not in used and ref != 1 and int(row["n"]) == size, "Incomplete contrast")
            used.add(signature)
            diffs = [g[event][duration][1][column]-g[event][duration][ref][column] for g in grid.values()]
            require(sum(diffs)/size == float(row["mean"]) and sum(v > 0 for v in diffs) == int(row["higher"])
                    and sum(v < 0 for v in diffs) == int(row["lower"]) and diffs.count(0) == int(row["equal"]),
                    "Different comparison")
        require(len(used) == 108, "Expected 108 comparisons per family")
        data[plan] = grid
    return data


def calendar():
    """Recover exact counts from the two schedule comparisons and the daily validation table."""
    metrics = ("edits", "tir", "tbr70", "tbr54", "rescues")
    columns = ("combined-spaced", "combined-standard", "trio-spaced", "trio-standard")
    result = {e: {col: [None]*5 for col in columns} for e in SCENARIOS}
    visits = defaultdict(int)
    for path in (RESULTS/"TA05/cadence-predictive.csv", RESULTS/"TA05/cadence-reference.csv",
                 ANALYSIS/"validation-combined-vs-trio.csv"):
        for row in rows(path):
            if row["metric"] not in metrics:
                continue
            if row["left_arm"] not in ("combined", "trio") or row["right_arm"] not in ("combined", "trio"):
                continue
            if row.get("policy", "standard") != "standard":
                continue
            metric, event = metrics.index(row["metric"]), row["scenario"]
            require(row["n_pairs"] == row["n_subjects"] == "8" and event in result, "Wrong calendar cohort")
            require(isclose(float(row["left"])-float(row["right"]), float(row["difference"]),
                            abs_tol=1e-10), "Inconsistent calendar contrast")
            for side in ("left", "right"):
                label = row[side+"_arm"]+"-"+row.get(side+"_policy", "standard")
                measured = metric in (1, 2, 3)
                total = float(row[side])*8*(86.4 if measured else 1)
                exact = round(total)
                require(0 <= exact and isclose(total, exact, abs_tol=1e-8, rel_tol=0) and
                        (not measured or (exact <= 8*8640 and exact % 5 == 0)), "Non-integral calendar counts")
                line = result[event][label]
                require(line[metric] in (None, exact), "Mismatched schedule totals across trials")
                line[metric] = exact
                visits[event, label, metric] += 1
    require(len(visits) == 100 and min(visits.values()) >= 2, "Unpaired schedule table")
    return result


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
                edits=edits, reviews=offers, diagnostic=diagnostic(), calendar=calendar(),
                comparison=sha(read(ANALYSIS/"primary-vs-trio.csv")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    deliver("study.js", "TrioReport", build(), write=parser.parse_args().write)
