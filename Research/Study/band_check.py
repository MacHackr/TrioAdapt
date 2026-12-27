"""TA-22. Audit a real synthetic trace, the discrete search and its raw-cache-independent input tape."""
from __future__ import annotations

from dataclasses import dataclass
from math import comb, exp, fsum
from struct import Struct

from band_math import Audit, compare, require
from metrics import LENGTH

# TA-01's frozen selection 329. Reconstructed without a forward simulator.
GAIN = .9150751024123807
INFLUENCE = .9842223891810669
REVERSION = 282.18766901027584
PASS = 1-exp(-5/46)
CARRY = 3*(1-PASS)/PASS
TAPE = Struct(f">{LENGTH}H")
KEYS = ("arm", "subject", "seed", "scenario", "policy")
BINS = ("noSignal", "protected", "noProposal", "shortHistory", "unordered", "smaller", "unchanged", "larger")
BLOCKS = ("low", "pending", "edges")
TOTALS = ("total", "valid", "warming", "rejected", "segments")


def coordinates(task):
    return {k: getattr(task, k) for k in KEYS}


def impulse(steps):
    # Three identical exponential lags: negative-binomial impulse, then a geometric decay.
    return fsum(comb(k-start+2, 2)*(1-PASS)**(k-start)*PASS**3*exp(-5*(steps-1-k)/REVERSION)
                for start in range(min(steps, 6)) for k in range(start, steps))/12


IMPULSE = (impulse(12), impulse(30))


def deviation(q, shift):
    lo, median, hi, _ = q
    return (2*shift**2 + 3*max(0., 84-lo+shift)**2 + max(0., hi-172-shift)**2 +
            (median-125-shift)**2/8)


def allowed(q, shift):
    return q[0]-shift >= 90 and q[1]-shift >= 114


def verify_search(pair, y, pending, profile, factor, original, chosen):
    """The feasible grid is contiguous and contains the initial proposal.

    The sum of hinge squares, a square and a strictly positive quadratic is strictly convex.
    Test the reported point against each feasible neighbour and the original. This also
    identifies the first minimizer in the specified tie order without repeating Swift's scan.
    """
    ceiling = min(80, 3*round(profile["hourly"]*20))
    require(1 <= original <= ceiling and 0 <= chosen <= ceiling)
    slope = profile["sensitivity"]*GAIN/(1+INFLUENCE*(factor-1))
    near, far = IMPULSE[0]*slope, IMPULSE[1]*slope
    low, waiting = y < 115, pending > 6
    edges = not (allowed(pair[0], near/20) and allowed(pair[1], far/20))

    def cost(index):
        if not 0 <= index <= ceiling:
            return None
        delta = (index-original)/20
        x, z = delta*near, delta*far
        if max(abs(x), abs(z)) > 6:
            return None
        if delta > 0 and (low or waiting or edges or not allowed(pair[0], x) or not allowed(pair[1], z)):
            return None
        return deviation(pair[0], x)+deviation(pair[1], z), index != original, index

    result = cost(chosen)
    require(result is not None, "TA-22: infeasible search result")
    for candidate in (original, chosen-1, chosen+1):
        alternative = cost(candidate)
        require(alternative is None or result <= alternative, "TA-22: inferior grid point or wrong tie break")
    return low, waiting, edges


def raster(row):
    if row["minutes"] == "":
        require(row["temp"] == "")
        return -2
    if row["minutes"] == "0":
        require(float(row["temp"]) == 0)
        return -1
    require(row["minutes"] == "30")
    rate = float(row["temp"])
    position = round(rate*20)
    require(0 <= position <= 80 and position/20 == rate == row["rate"])
    return position


@dataclass
class Memory:
    a: float
    b: float
    c: float

    @classmethod
    def initial(cls, hourly):
        return cls(*[hourly/12*CARRY/3]*3)

    def advance(self, receipt):
        self.a += receipt
        out = self.a*PASS
        self.a -= out
        self.b += out
        out = self.b*PASS
        self.b -= out
        self.c += out
        self.c -= self.c*PASS


def check_profile(p, row):
    require(type(p) is dict and p.keys() == {"start", "hourly", "sensitivity", "scale"})
    require(type(p["start"]) is int and p["start"] == row["step"])
    require(p["scale"] == row["scale"] and 0 < p["scale"] <= 2)
    require(0 < p["hourly"] <= 4 and 0 < p["sensitivity"] < 1000)
    require(round(p["hourly"]*20)/20 == p["hourly"])


def check_step(row, prediction, proposal, memory, profile, choices):
    require(type(proposal) is int and -2 <= proposal <= 80 and row["micro"] == 0)
    require(row["state"] in ("guarded", "waiting", "tracking", "adapting"))
    selected = raster(row)
    if prediction is None:
        reason = "noSignal"
    elif row["state"] in ("guarded", "waiting"):
        reason = "protected"
    elif proposal <= 0:
        reason = "noProposal"
    elif min(q[3] for q in prediction) < 24:
        reason = "shortHistory"
    elif not all(q[0] <= q[1] <= q[2] for q in prediction):
        reason = "unordered"
    else:
        pending = memory.a+memory.b+memory.c+row["meal"]-profile["hourly"]/12*CARRY
        flags = verify_search(prediction, row["cgm"], pending, profile, row["factor"], proposal, selected)
        for key, flag in zip(BLOCKS, flags, strict=True):
            choices[key] += flag
        choices["smaller" if selected < proposal else "larger" if selected > proposal else "unchanged"] += 1
        return
    require(selected == proposal, "TA-22: unapproved decision change")
    choices[reason] += 1


def input_code(sensor, event, restart):
    require(sensor is None or type(sensor) is int and 39 <= sensor <= 400)
    return (sensor or 0) | (512 if event else 0) | (1024 if restart else 0)


def replay(arm, tape):
    audit = Audit(arm)
    require(len(tape) == TAPE.size)
    for i, word in enumerate(TAPE.unpack(tape)):
        value, event, restart = word & 511, bool(word & 512), bool(word & 1024)
        require(word < 2048 and (value == 0 or 39 <= value <= 400) and (i != 0 or not restart))
        audit.feed(value or None, event, restart)
    return audit.report()


def validate_totals(forecast, choices):
    require(choices.keys() == set(BINS+BLOCKS))
    require(all(type(n) is int and 0 <= n <= LENGTH for n in choices.values()))
    require(sum(choices[k] for k in BINS) == forecast["total"] == LENGTH)
    require(choices["noSignal"] == LENGTH-forecast["valid"])
    require(max(choices[k] for k in BLOCKS) <= choices["smaller"]+choices["unchanged"])


def checked(task, rows, evidence):
    """Exhaustively check every input, pending forecast, grid restriction and summary field."""
    require(evidence.keys() == {"report", "profiles", "proposals"})
    audit = Audit(task.arm)
    codes = []
    profiles = iter(evidence["profiles"])
    profile = memory = previous = None
    choices = dict.fromkeys(BINS+BLOCKS, 0)
    for row, base in zip(rows, evidence["proposals"], strict=True):
        restart = profile is not None and row["scale"] != profile["scale"]
        if profile is None or restart:
            profile = next(profiles, None)
            check_profile(profile, row)
        require(row["step"] == len(codes))
        if memory is None:
            memory = Memory.initial(profile["hourly"])
        else:
            memory.advance(previous)
        previous = row["total"]
        event = row["reported"]+row["rescue"] > 0
        codes.append(input_code(row["cgm"], event, restart))
        forecast = audit.feed(row["cgm"], event, restart)
        check_step(row, forecast, base, memory, profile, choices)
    require(not list(profiles) and len(codes) == LENGTH)
    record = dict(forecast=audit.report(), choices=choices)
    validate_totals(record["forecast"], choices)
    compare(record, evidence["report"])
    return record, TAPE.pack(*codes)


def tables(task, report):
    audit = report["forecast"]
    validate_totals(audit, report["choices"])
    key = coordinates(task)
    totals = dict(**key, **{k: audit[k] for k in TOTALS}, **report["choices"])
    cells = [dict(**key, **c) for c in audit["cells"]]
    return totals, cells
