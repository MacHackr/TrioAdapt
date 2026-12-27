"""TA-18 independent finite-state check. Visit feasible final sample counts, allowing dropouts."""
from __future__ import annotations

from functools import lru_cache
from itertools import product

from certainty import DOWN, KEEP, LEADS, UP, Clock
from metrics import DAY


@lru_cache(maxsize=131072)
def endings(n, low, very, high, remaining):
    """For each size enumerate attainable action classes by integer quotas, without the forced-action formula."""
    possible = set()
    for additional in range(max(0, 260-n), remaining+1):
        m = n+additional
        max_low = m//25
        max_very = m//100
        max_high = m//4
        low_to_block = (m+99)//100
        if very+additional > max_very or low+additional > max_low:
            possible.add(DOWN)
        if very <= max_very and low <= max_low:
            if low < low_to_block and high+additional > max_high:
                possible.add(UP)
            # Assign some additions to [54,69] and all others to the target zone.
            if high <= max_high or min(max_low, low+additional) >= low_to_block:
                possible.add(KEEP)
        if len(possible) == 3:
            break
    if n < 260:
        possible.add(KEEP)  # all remaining observations may fail
    return sum(possible)


def traceback(values, locked):
    """Start at the last measurement and erase one at a time. Latest unresolved state fixes the clock."""
    if len(values) != DAY or any(c not in (0, 1, 2, 3, None) for c in values):
        raise ValueError("Unexpected action tape")
    n = DAY-values.count(None)
    low = values.count(0)+values.count(1)
    very, high = values.count(0), values.count(3)
    for remaining in range(DAY+1):
        yield KEEP if locked else endings(n, low, very, high, remaining)
        if remaining < DAY:
            c = values[DAY-remaining-1]
            n -= c is not None
            low -= c in (0, 1)
            very -= c == 0
            high -= c == 3


def read_clock(reverse):
    end = {DOWN: "down", UP: "up", KEEP: "keep"}[reverse[0]]
    first = max(i*5 for i, mask in enumerate(reverse) if mask in (DOWN, UP, KEEP))
    known = None
    if end != "keep":
        other = DOWN if end == "up" else UP
        known = max(i*5 for i, mask in enumerate(reverse) if not mask & other)
    return Clock(end, first, known, tuple(reverse[m//5] for m in LEADS))


def enumerate_endings(n, low, very, high, remaining):
    """Direct enumeration for short windows. Use only in tests."""
    possible = set()
    for suffix in product((None, 39, 54, 100, 400), repeat=remaining):
        new = [x for x in suffix if x is not None]
        total = n+len(new)
        a = low+sum(x < 70 for x in new)
        b = very+sum(x < 54 for x in new)
        c = high+sum(x > 180 for x in new)
        if 10*total < 9*DAY:
            possible.add(KEEP)
        elif 100*a > 4*total or 100*b > total:
            possible.add(DOWN)
        elif 100*c > 25*total and 100*a < total:
            possible.add(UP)
        else:
            possible.add(KEEP)
    return sum(possible)
