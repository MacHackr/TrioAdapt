"""TA-09b. Reachability of the five standard synthetic review events with a partially known day."""
from __future__ import annotations

import argparse
import csv
from itertools import combinations_with_replacement
import json
from pathlib import Path

from fork_runner import publish
from notice import CALIBRATION, DAY, DIRECTIONS, SUBJECTS, SCENARIOS, digest, valid
from notice_capture import SWIFT
from notice_model import bound, threshold
from notice_runner import TRAINING, frozen

HERE = Path(__file__).parent
OUTPUT = TRAINING.parent / "Timing"
SOURCE = SWIFT / "Generated/ReviewPriority.swift"
HORIZONS = (360, 60, 30, 15, 10, 5, 0)
DOWN, UP = 1, 2


def feasible(n, low, very, high, remaining, locked):
    """Bit mask. Unobserved measurements may be any valid value or missing."""
    total = n + remaining
    if locked or 10 * total < 9 * DAY:
        return 0
    down = 100 * (low + remaining) > 4 * total or 100 * (very + remaining) > total
    up = 100 * (high + remaining) > 25 * total and 100 * low < total
    return DOWN * down + UP * up


def possibilities(prefix, lead, locked):
    if type(lead) is not int or lead not in HORIZONS or type(locked) is not bool:
        raise ValueError("Invalid lead time or lock")
    remaining = lead // 5
    readings = valid(prefix, DAY-remaining)
    return feasible(len(readings), sum(x < 70 for x in readings), sum(x < 54 for x in readings),
                    sum(x > 180 for x in readings), remaining, locked)


def decision(n, low, very, high):
    """Use exactly the integer daily observer with no prior lock, on already completed counts."""
    if n < 260:
        return 0
    if 25*low > n or 100*very > n:
        return DOWN
    if 4*high > n and 100*low < n:
        return UP
    return 0


def completions(r):
    # The observer depends only on frequencies in five disjoint categories. Permutations are equivalent.
    for values in combinations_with_replacement((None, 39, 54, 70, 181), r):
        data = [x for x in values if x is not None]
        yield len(data), sum(x < 70 for x in data), sum(x < 54 for x in data), sum(x > 180 for x in data)


def certificate():
    """Cover every reachable threshold region, including strict equalities and incomplete data."""
    proofs = []
    for r in range(4):
        endings = tuple(completions(r))
        count, answer = 0, [0] * 4
        # Below 259-r even a complete suffix cannot reach 260. Test that boundary as well.
        for n in range(259-r, DAY-r+1):
            # For n_final <= 288, counts beyond 12/3/73 have the same decisions as at those bounds.
            # Capping preserves very <= low and low + high <= n. Every representative occurs.
            for low in range(13):
                for very in range(min(3, low) + 1):
                    for high in range(74):
                        observed = 0
                        for dn, dl, dv, dh in endings:
                            observed |= decision(n+dn, low+dl, very+dv, high+dh)
                        if (observed != feasible(n, low, very, high, r, False)
                                or feasible(n, low, very, high, r, True)):
                            raise ValueError(f"Wrong bound {(r, n, low, very, high)}")
                        if r == 3 and n+r >= 260 and not observed & DOWN:
                            raise ValueError("Three unresolved observations must allow a low event")
                        count += 1
                        answer[observed] += 1
        proofs.append(dict(remaining=r, prefixes=count, endings=len(endings),
                           combinations=count*len(endings), possible=answer))
    return proofs


def groups():
    by = {direction: {} for direction in DIRECTIONS}
    with (TRAINING/"groups.csv").open(newline="") as stream:
        for record in csv.DictReader(stream):
            subject, seed = int(record["subject"]), int(record["seed"])
            scenario, direction = record["scenario"], record["direction"]
            ident = subject, seed, scenario
            if (subject not in SUBJECTS or seed not in CALIBRATION or scenario not in SCENARIOS
                    or direction not in DIRECTIONS or ident in by[direction]
                    or record["family"] != ("sim" if subject in (1, 2) else "hov")
                    or not 1 <= int(record["events"]) <= 6):
                raise ValueError("Nondevelopment or duplicate group in the frozen archive")
            by[direction][ident] = int(record["minimum"])
    if sum(map(len, by.values())) != 389:
        raise ValueError("All calibration groups are required")
    return {direction: threshold(values) for direction, values in by.items()}


def model():
    weights = frozen()
    if any(item["threshold"] is not None for item in weights.values()):
        raise ValueError("The original TA-09 rankings have changed")
    limits = groups()
    selected = {}
    for direction in DIRECTIONS:
        value = limits[direction]["threshold"]
        if type(value) is not int:
            raise ValueError("The pooled calibration needs a finite threshold")
        selected[direction] = dict(weights[direction], threshold=value)
        bound(selected[direction])
    return selected, limits


def swift(limits):
    up, down = (limits[k]["threshold"] for k in DIRECTIONS)
    return f"""// Generated by Research/Study/review_bound.py. TA-09b synthetic scheduling only.
extension TrioAdapt.NoticeModel {{
    static var priority: Self {{
        let base = Self.selected
        return Self(
            up: Rank(intercept: base.up.intercept, weights: base.up.weights, threshold: {up}),
            down: Rank(intercept: base.down.intercept, weights: base.down.weights, threshold: {down})
        )
    }}
}}
""".encode()


def identity():
    files = [HERE/"REVIEW_BOUND.md", HERE/"review_bound.py", TRAINING/"parity.json",
             TRAINING/"ranking.json", TRAINING/"groups.csv", SWIFT/"Generated/NoticeRanks.swift",
             SWIFT/"Scenario.swift"]
    return {path.name: digest(path.read_bytes()) for path in files}


def verify(write=False):
    _, limits = model()
    source = swift(limits)
    summary = dict(pooled=limits, inputs=identity(), horizons_minutes=HORIZONS, source=digest(source),
                   proof=certificate(), flags={"neither": 0, "down": DOWN, "up": UP, "both": DOWN | UP})
    data = (json.dumps(summary, indent=2, sort_keys=True)+"\n").encode()
    if write:
        OUTPUT.mkdir(parents=True, exist_ok=True)
        publish(SOURCE.parent, SOURCE.name, source)
        publish(OUTPUT, "bound.json", data)
    if (OUTPUT/"bound.json").read_bytes() != data or SOURCE.read_bytes() != source:
        raise ValueError("The reachability certificate or pooled ranks changed")
    print("Verified", sum(row["combinations"] for row in summary["proof"]), "completions")
    print("Pooled thresholds for early planning only", limits)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    verify(parser.parse_args().write)
