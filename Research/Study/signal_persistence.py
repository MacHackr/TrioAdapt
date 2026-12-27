"""TA-27. Rolling-window persistence after the first factor hit. No dosing or model inputs."""
from __future__ import annotations

from itertools import accumulate, pairwise
from math import isfinite

from metrics import timing

DAY = 288
WINDOW = 72
EVENTS = ("stable", "up", "down", "pulseUp", "pulseDown")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def summarize(flags):
    """Time is the right endpoint in 5-minute steps. No windows cross the start."""
    n = len(flags)
    require(n >= WINDOW and all(type(x) is bool for x in flags), "Expected at least 72 Boolean readings")
    totals = list(accumulate(flags, initial=0))
    windows = [totals[t]-totals[t-WINDOW] >= 58 for t in range(WINDOW, n+1)]
    first = next((t for t, ok in enumerate(windows, WINDOW) if ok), None)
    changes = [(t, b) for t, (a, b) in enumerate(pairwise(windows), WINDOW+1) if a != b]
    losses = [t for t, b in changes if not b]
    # The first window itself is not a transition from a measured failure.
    permanent = next((t+1 for t in range(n, WINDOW-1, -1) if not windows[t-WINDOW]), WINDOW)
    if permanent > n:
        permanent = None

    def by(t):
        return int(first is not None and first <= t) if t <= n else None

    def holds(a, b):
        return int(all(windows[a-WINDOW:b-WINDOW+1])) if a <= b <= n else None

    return dict(steps=n, first_tick=first, first_loss_tick=losses[0] if losses else None,
                transitions=len(changes), losses=len(losses), permanent_tick=permanent,
                hit=int(first is not None), by24=by(DAY), by48=by(2*DAY),
                holds24to48=holds(DAY, 2*DAY), holds24toEnd=holds(DAY, n),
                holds48toEnd=holds(2*DAY, n), relapse=int(bool(losses)), last=int(windows[-1]))


def flags(data, direction):
    prior = data["preFactor"]
    factors = data["factors"]
    require(len(factors) == 6*DAY and all(type(v) in (float, int) and isfinite(v) and v > 0
                                         for v in [prior, *factors]), "Malformed six-day factor history")
    ratios = (v/prior for v in factors)
    if direction == "up":
        return [v >= 1.125 for v in ratios]
    if direction == "down":
        return [v <= 0.875 for v in ratios]
    require(direction == "return", "Unknown direction")
    return [abs(v-1) <= 0.10+1e-12 for v in ratios]


def clock(rows):
    """Eight clocks per unit. Verify the legacy endpoints and paired histories."""
    require(set(rows) == set(EVENTS), "Need all five fixed scenarios")
    start = rows["stable"]["preFactor"]
    require(all(x["preFactor"] == start for x in rows.values()), "Different baseline medians")
    result = {}
    for direction in ("up", "down"):
        pulse = "pulse"+direction.capitalize()
        require(rows[direction]["factors"][:DAY] == rows[pulse]["factors"][:DAY],
                "Mismatched first day between sustained and short disturbance")
        result["stable", direction] = summarize(flags(rows["stable"], direction))
        result[direction, direction] = summarize(flags(rows[direction], direction))
        result[pulse, direction] = summarize(flags(rows[pulse], direction)[:DAY])
        result[pulse, "return"] = summarize(flags(rows[pulse], "return")[DAY:])
    for name in EVENTS:
        legacy = timing(name, rows[name]["factors"], start)
        if name == "stable":
            require(legacy["false_shift"] == max(result[name, d]["hit"] for d in ("up", "down")),
                    "False-shift clock differs")
        else:
            direction = "up" if name.lower().endswith("up") else "down"
            for field, mode in (("response_h", direction), ("return_h", "return")):
                if mode == "return" and not name.startswith("pulse"):
                    continue
                tick = result[name, mode]["first_tick"]
                require(legacy[field] == (None if tick is None else tick/12), "Original clock differs")
    return result


def joint(clocks, glucose=None):
    """Use the same profile and seed in both directions. No conditional denominators."""
    complete = [clocks[d, d] for d in ("up", "down")]
    pulses = [("pulseUp", "up"), ("pulseDown", "down")]
    both = {key: int(all(c[key] for c in complete))
            for key in ("hit", "by24", "by48", "holds24to48", "holds24toEnd", "holds48toEnd")}
    responds = int(all(clocks[p, d]["hit"] for p, d in pulses))
    returns24 = int(all(clocks[p, "return"]["by24"] for p, _ in pulses))
    holds = int(all(clocks[p, "return"]["holds24toEnd"] for p, _ in pulses))
    quiet = int(not any(clocks["stable", d]["hit"] for d in ("up", "down")))
    result = dict(**both, quiet=quiet, pulses=responds, returns24=returns24,
                  pulse_then_return=responds*returns24, returns_hold=holds,
                  pulse_then_hold=responds*holds, all_first=both["by24"]*responds*returns24*quiet,
                  all_hold=both["holds24toEnd"]*responds*holds*quiet,
                  all_hold48_long=both["holds48toEnd"]*responds*holds*quiet)
    for criterion in ("six", "goal"):
        value = (int(all(glucose[d][criterion] for d in ("up", "down"))) if glucose is not None else None)
        result[criterion] = value
        for limit in ("24", "48"):
            held = both["holds"+limit+"toEnd"]
            result[criterion+"_hold"+limit] = held*value if value is not None else None
    return result
