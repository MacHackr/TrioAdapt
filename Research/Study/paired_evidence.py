"""Verify the stored TA-13 evidence without a second copy of the large trial archives."""
from __future__ import annotations

import csv
from dataclasses import replace
from itertools import product
import json
from math import isclose, isfinite
from statistics import fmean

from inference import HASH, count_at
from metrics import DAY, HOUR, WINDOW
from paired_runner import DEST, FILES, manifest, matrix
from paired_time import CHECKS, CUTS, EVENTS, INDICATORS, LEVELS, N, PULSES, ticks
from paired_trace import CELLS, DIRECTIONS, OUTCOMES, POLICIES
from prefix_controls import signature
from regime_selection import signature as verify_hashes

FIELDS = {"arm", "scenario", "policy", "level", "first", "next_direction"}
HASHES = {"invariant", "warmup", "sha256", "stimuli", "common_72h", "decision_at_return"}
MEASURES = {"difference", "absolute", "peak", *(x+"_"+k for x in LEVELS for k in ("difference", "absolute"))}
FORKS = ("sensor", "decision", "factor", "total", "review", "profile", "rescue")
LIMIT = 5*DAY


def value(key, text):
    if text is None:
        raise ValueError("Missing column")
    if key in HASHES:
        if not HASH.fullmatch(text):
            raise ValueError("Invalid trial hash")
        return text
    if text == "":
        return None
    if key in FIELDS:
        return text
    if key in MEASURES:
        x = float(text)
        if not isfinite(x):
            raise ValueError("Nonfinite effect")
        return x
    return int(text)


def read(path):
    with path.open(newline="") as src:
        reader = csv.DictReader(src)
        if not reader.fieldnames or len(reader.fieldnames) != len(set(reader.fieldnames)):
            raise ValueError("Missing or repeated column headings")
        return [{k: value(k, v) for k, v in r.items()} for r in reader]


def ordered(rows, keys, expected):
    got = [tuple(r[k] for k in keys) for r in rows]
    if got != list(expected):
        raise ValueError("Missing or duplicated cases or shifted clock")
    return dict(zip(got, rows, strict=True))


def require(condition):
    if not condition:
        raise ValueError("Inconsistent paired-time evidence")


def verify_sources(c, group, prior):
    runs = ordered(group["sources"], ("scenario", "policy"), CELLS)
    for k in ("warmup", "invariant"):
        require(len({x[k] for x in runs.values()}) == 1)
    for (s, rule), r in runs.items():
        previous = prior[replace(c, scenario=s, policy=rule)]
        require(all(r[k] == previous[k] for k in ("sha256", "stimuli")))
    splits = ordered(group["forks"], ("scenario", "policy"), product(PULSES, POLICIES))
    for (p, _), r in splits.items():
        require(r["common_72h"] == splits[p, "fixed"]["common_72h"])
        require(all(r[k] is None or r["sensor"] is not None and 1 <= r["sensor"] <= r[k] < LIMIT
                    for k in FORKS))
        for k in ("factor", "total"):
            require(r[k] is None or r["decision"] is not None and r["decision"] <= r[k])
        if r["policy"] == "fixed":
            require(r["review"] is None and r["profile"] is None)


def proposal(base, day):
    inside, low, very = (count_at(base[f"d{day}_"+key], DAY) for key in OUTCOMES)
    high = DAY-inside-low
    require(0 <= very <= low <= DAY and high >= 0)
    if low*100 > DAY*4 or very*100 > DAY:
        return "down"
    return "up" if high*100 > DAY*25 and low*100 < DAY else "stable"


def interventions(base):
    """Reconstruct the five decisions from the previously published daily zone counts."""
    events = []
    for day in range(1, 6):
        direction = proposal(base, day)
        if direction == "stable" or events and day-events[-1][0] < 2:
            continue
        # Five appointments, at least two days apart, cannot exceed three changes.
        events.append((day, direction))
    require(len(events) == base["edits"])
    for d in DIRECTIONS:
        require(sum(x == d for _, x in events) == base["reviews_"+d])
    return events


def zones(row, prefix, length):
    good, low, very = (row[prefix+k] for k in INDICATORS)
    require(0 <= very <= low <= length-good and 0 <= good <= length)


def verify_reviews(c, group, prior, blocks):
    daily = ordered(group["reviews"], ("scenario",), ((s,) for s in PULSES))
    for (s,), r in daily.items():
        old = prior[replace(c, scenario=s)]
        new = prior[replace(c, scenario=s, policy="standard")]
        require(r["first"] == proposal(old, 1) == proposal(new, 1))
        require(r["changed"] == int(r["first"] in DIRECTIONS))
        require(r["edits"] == new["edits"] and r["edits"] >= r["changed"])
        later = [e for e in interventions(new) if e[0] > 1]
        require((r["next_day"], r["next_direction"]) == (later[0] if later else (None, None)))
        require(r["different_end"] == int(new["reviews_up"] != new["reviews_down"]))
        window = blocks[s][4:8]
        for name, result in (("fixed_", old), ("daily_", new)):
            for level in LEVELS:
                zones(r, name+level+"_", DAY)
            require(0 <= r[name+"rescues"] <= result["rescues"])
            for k, metric in zip(INDICATORS, OUTCOMES, strict=True):
                require(r[name+"cgm_"+k] == count_at(result["d2_"+metric], DAY))
        for field in ("rescues", *(level+"_"+k for level in LEVELS for k in INDICATORS)):
            expected = sum(x[field] for x in window)
            require(r["fixed_"+field] == expected)
            if not r["changed"]:
                require(r["daily_"+field] == expected)


def verify_blocks(c, group, prior):
    rows = ordered(group["blocks"], ("scenario", "begin"), product(EVENTS, range(0, N, WINDOW)))
    blocks = {s: [rows[s, t] for t in range(0, N, WINDOW)] for s in EVENTS}
    for s, bins in blocks.items():
        require(all(r["end"] == r["begin"]+WINDOW for r in bins))
        for name, task in (("", s), ("stable_", "stable")):
            old = prior[replace(c, scenario=task)]
            require(all(0 <= r[name+"rescues"] <= WINDOW for r in bins))
            require(sum(r[name+"rescues"] for r in bins) == old["rescues"])
            for level in LEVELS:
                tag = name+level+"_"
                previous = "" if level == "cgm" else "plasma_"
                for r in bins:
                    zones(r, tag, WINDOW)
                    require(abs(r[level+"_difference"]) <= r[level+"_absolute"] + 1e-10)
                for k, metric in zip(INDICATORS, OUTCOMES, strict=True):
                    require(sum(r[tag+k] for r in bins) == count_at(old[previous+metric], N))
                    if level == "cgm":
                        for day in range(6):
                            require(sum(r[tag+k] for r in bins[day*4:day*4+4]) ==
                                    count_at(old[f"d{day+1}_"+metric], DAY))
            if task == "stable":
                require(all(r[k] == blocks[EVENTS[0]][i][k] for i, r in enumerate(bins)
                            for k in r if k.startswith("stable_")))
    return blocks


def verify_distances(group, blocks):
    rows = ordered(group["distances"], ("scenario", "level", "limit"), product(EVENTS, LEVELS, CUTS))
    for (s, level, limit), r in rows.items():
        begin = DAY if s in PULSES else 0
        n = N-begin
        require(r["ticks"] == n and r["windows"] == n-WINDOW+1 and r["begin"] == begin)
        require(0 <= r["violations"] <= r["windows"] and r["clean"] == int(r["violations"] == 0))
        first, last = r["first_pass"], r["last_miss"]
        require((last is None) == bool(r["clean"]) and (first is None) == (r["violations"] == r["windows"]))
        require(all(x is None or WINDOW <= x <= n for x in (first, last)))
        require(first is None or last is None or first != last)
        require(r["relapse"] == int(first is not None and last is not None and first < last))
        end = 0 if last is None else (None if last == n else last+1)
        require(r["permanent"] == end and r["unresolved"] == int(end is None))
        require(r["restricted"] == (n if end is None else end))
        require(all(r[f"by{h}"] == int(end is not None and end <= h*HOUR) for h in CHECKS))
        for k in ("absolute", "difference"):
            require(isclose(r[k], fmean(x[level+"_"+k] for x in blocks[s][begin//WINDOW:]), abs_tol=1e-9))
        require(0 <= r["absolute"] <= r["peak"] + 1e-10)
        earlier = rows[s, level, CUTS[0]]
        require(earlier["peak"] == r["peak"])
        if limit != CUTS[0]:
            narrower = rows[s, level, CUTS[CUTS.index(limit)-1]]
            require(narrower["violations"] >= r["violations"] and narrower["restricted"] >= r["restricted"])


def verify(c, group, prior):
    for name in FILES:
        require(all((r["arm"], r["subject"], r["seed"]) == (c.arm, c.subject, c.seed) for r in group[name]))
    verify_sources(c, group, prior)
    blocks = verify_blocks(c, group, prior)
    verify_distances(group, blocks)
    verify_reviews(c, group, prior, blocks)
    times = ordered(group["factors"], ("scenario",), [(k,) for k in EVENTS])
    for (s,), r in times.items():
        original = prior[replace(c, scenario=s)]
        for field, attr in (("response", "response_h"), ("return", "return_h")):
            require(ticks(original[attr]) == r["prior_"+field])
            cap = (DAY if s in PULSES else N) if field == "response" else (LIMIT if s in PULSES else 0)
            require(r["twin_"+field] is None or WINDOW <= r["twin_"+field] <= cap)


def evidence(plan, stage, folder=DEST/"Measurements"):
    stem = plan+"-"+stage
    units, prior = matrix(plan, stage)
    path = folder/(stem+".json")
    receipt = json.loads(path.read_bytes())
    files = {k: stem+"-"+k+".csv" for k in FILES}
    verify_hashes(receipt, folder, list(files.values()))
    expected = manifest(plan, stage, prior)
    sizes = {k: len(units)*n for k, n in FILES.items()}
    require(receipt == dict(**expected, rows=sizes, outputs=receipt["outputs"]))
    rows = {k: read(folder/name) for k, name in files.items()}
    require(all(len(rows[k]) == sizes[k] for k in files))
    worlds = {}
    drives = {}
    for i, c in enumerate(units):
        group = {k: rows[k][i*n:(i+1)*n] for k, n in FILES.items()}
        try:
            verify(c, group, prior)
        except Exception as exc:
            raise ValueError(f"{c.key}: mismatched paired history") from exc
        cohort = (c.subject, 9300 if plan == "offset" else c.seed)
        external = group["sources"][0]["invariant"]
        require(drives.setdefault(cohort, external) == external)
        worlds[c] = group
    return worlds, signature(path)
