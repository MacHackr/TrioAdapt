"""TA-20 exact two-world schedule bounds. All masks are retrospective, never control inputs."""
from __future__ import annotations

from dataclasses import dataclass

from necessity import MASKS, Branch, meets, partition, validate_vector

RULES = ("known", "skip", "offer", "first", "calendar")
STATES = ("unreachable", "incompatible", "extra", "attained")


@dataclass(frozen=True)
class Optimum:
    feasible: int
    fewer_both: int
    witness: tuple[int, int, int] | None

    @property
    def cost(self):
        return None if self.witness is None else self.witness[0]


def validate(source):
    if (len(source) != len(MASKS) or any(
            x is not None and (type(x) is not int or not 0 <= x <= 3) for x in source)):
        raise ValueError("Need one integer cost or an explicit absence for each of 32 plans")


def first_day(left, right):
    """First choice and day-one glucose counts are independent of all later opportunities."""
    pairs = (partition(left), partition(right))
    first = {(item.loss[7:10], item.possible & 1) for side in pairs for item in side.values()}
    if len(first) != 1:
        raise ValueError("Unequal first-day history or action opportunity")
    for plans in pairs:
        for i in MASKS:
            if (plans[i].executed & 1) != (i & plans[0].possible & 1):
                raise ValueError("First decision changes before future information is available")
    return pairs


def costs(plans: dict[int, Branch], target, lens):
    validate_vector(target)
    return tuple(plans[i].executed.bit_count() if meets(plans[i].loss, target, lens) else None for i in MASKS)


def reduced(x, y, baseline):
    """Minimize on each side separately, conditional on the known first decision."""
    validate(x)
    validate(y)
    if len(baseline) != 2 or any(type(n) is not int or not 0 <= n <= 3 for n in baseline):
        raise ValueError("Need two integer target edit counts")
    u, v = baseline

    def records(series, bit):
        return [(n, i) for i, n in enumerate(series) if n is not None and (bit is None or i % 2 == bit)]

    def independent(bit):
        a, b = records(x, bit), records(y, bit)
        if not a or not b:
            return Optimum(0, 0, None)
        left, i = min(a)
        right, j = min(b)
        return Optimum(len(a)*len(b), sum(c < u for c, _ in a)*sum(c < v for c, _ in b), (left+right, i, j))

    skip, offer = independent(0), independent(1)
    shared = [r.witness for r in (skip, offer) if r.witness is not None]
    first = Optimum(skip.feasible+offer.feasible, skip.fewer_both+offer.fewer_both, min(shared, default=None))
    same = [i for i in MASKS if x[i] is not None and y[i] is not None]
    calendar = Optimum(len(same), sum(x[i] < u and y[i] < v for i in same),
                       min(((x[i]+y[i], i, i) for i in same), default=None))
    return dict(known=independent(None), skip=skip, offer=offer, first=first, calendar=calendar)


def exhaustive(x, y, baseline):
    """Independent literal enumeration. Evaluate all 1,024 ordered pairs before restrictions."""
    counters = {rule: [0, 0, None] for rule in RULES}
    for i, a in enumerate(x):
        for j, b in enumerate(y):
            if a is None or b is None:
                continue
            allowed = ["known"]
            if ((i ^ j) & 1) == 0:
                allowed += ["first", "offer" if i & 1 else "skip"]
                if i == j:
                    allowed.append("calendar")
            for rule in allowed:
                r = counters[rule]
                r[0] += 1
                if a < baseline[0] and b < baseline[1]:
                    r[1] += 1
                witness = (a+b, i, j)
                if r[2] is None or witness < r[2]:
                    r[2] = witness
    return {k: Optimum(*r) for k, r in counters.items()}


def classify(known, restricted):
    if not 0 <= restricted.feasible <= known.feasible or not 0 <= restricted.fewer_both <= known.fewer_both:
        raise ValueError("A restriction cannot create a new solution")
    if not known.feasible:
        return "unreachable", None
    if not restricted.feasible:
        return "incompatible", None
    if restricted.cost < known.cost:
        raise ValueError("The unrestricted bound cannot be worse")
    return ("extra" if restricted.cost > known.cost else "attained"), restricted.cost-known.cost


def analysis(x, y, baseline):
    result = reduced(x, y, baseline)
    if result != exhaustive(x, y, baseline):
        raise ValueError("Disagreement with 1,024 explicit schedule pairs")
    known = result["known"]
    classify(result["first"], result["calendar"])
    output = dict(longTarget=baseline[0], shortTarget=baseline[1], zeroTarget=int(0 in baseline))
    for label, series in (("long", x), ("short", y)):
        valid = [(cost, i) for i, cost in enumerate(series) if cost is not None]
        output[label+"Plans"] = len(valid)
        output[label+"Min"] = min((n for n, _ in valid), default=None)
        for bit in (0, 1):
            output[label+"Min"+str(bit)] = min((n for n, i in valid if i % 2 == bit), default=None)
        # One character per mask in numerical order, including all unachievable plans.
        output[label+"Costs"] = "".join("-" if n is None else str(n) for n in series)
    for rule in RULES:
        item = result[rule]
        status, extra = classify(known, item)
        output[rule+"Plans"] = item.feasible
        output[rule+"FewerPlans"] = item.fewer_both
        output[rule+"Min"] = item.cost
        output[rule+"Long"] = None if item.witness is None else item.witness[1]
        output[rule+"Short"] = None if item.witness is None else item.witness[2]
        if rule != "known":
            output[rule+"Status"] = status
            output[rule+"Extra"] = extra
    if known.feasible and output["longMin"] + output["shortMin"] != known.cost:
        raise ValueError("World minima disagree")
    return output
