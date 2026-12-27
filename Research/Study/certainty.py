"""TA-18. Actions possible at the end of one synthetic standard review day."""
from __future__ import annotations

from base64 import b64decode, b64encode
from dataclasses import dataclass

from metrics import DAY

LEADS = (360, 140, 120, 60, 30, 15, 10, 5, 0)
DOWN, UP, KEEP = 1, 2, 4
EDIT = DOWN | UP
ALL = EDIT | KEEP
DIRECTION = {DOWN: "down", UP: "up", KEEP: "keep"}


def band(reading):
    if type(reading) is not int or not 39 <= reading <= 400:
        raise ValueError("A nominal five-minute reading is required")
    return 0 if reading < 54 else 1 if reading < 70 else 2 if reading <= 180 else 3


def pack(values):
    """Four consecutive two-bit classes per byte, earliest in the most significant bits."""
    if len(values) != DAY or any(type(c) is not int or not 0 <= c < 4 for c in values):
        raise ValueError("Expected 288 four-level measurements")
    octets = bytes((a << 6) | (b << 4) | (c << 2) | d for a, b, c, d in zip(*[iter(values)]*4, strict=True))
    return b64encode(octets).decode("ascii")


def unpack(code):
    raw = b64decode(code, validate=True)
    values = tuple((b >> k) & 3 for b in raw for k in (6, 4, 2, 0))
    if pack(values) != code:
        raise ValueError("Ambiguous clock record")
    return values


def possibilities(n, low, very, high, r, locked):
    """Includes all missing-value patterns. KEEP is possible if neither direction is forced."""
    total = n+r
    if not (0 <= very <= low <= n-high <= n <= total <= DAY):
        raise ValueError("Inconsistent prefix counters")
    if locked or 10*total < 9*DAY:
        return KEEP
    down = 100*(low+r) > 4*total or 100*(very+r) > total
    up = 100*(high+r) > 25*total and 100*low < total
    forced_down = 100*low > 4*total or 100*very > total
    forced_up = 100*high > 25*total and low+r <= 2
    keep = 10*n < 9*DAY or not (forced_down or forced_up)
    return DOWN*down + UP*up + KEEP*keep


def prefixes(values, locked):
    """Decide on the known prefix only, then ingest one symbol for the next instant."""
    if len(values) != DAY:
        raise ValueError("A review spans one day")
    n = low = very = high = 0
    yield possibilities(n, low, very, high, DAY, locked)
    for i, category in enumerate(values, 1):
        if category is not None:
            if type(category) is not int or category not in range(4):
                raise ValueError("Unknown observation class")
            n += 1
            low += category < 2
            very += category == 0
            high += category == 3
        yield possibilities(n, low, very, high, DAY-i, locked)


@dataclass(frozen=True)
class Clock:
    action: str
    certain: int
    direction: int | None
    masks: tuple[int, ...]

    def fields(self):
        return dict(action=self.action, certain=self.certain, direction=self.direction,
                    **dict(zip(("mask_"+str(m) for m in LEADS), self.masks, strict=True)))

    def invited(self, minutes):
        return int(bool(self.masks[LEADS.index(minutes)] & EDIT))


def clock(states):
    """Describe the information history after the day. No knowledge of later values is used to invite."""
    states = tuple(states)
    if (len(states) != DAY+1 or states[-1] not in DIRECTION or any(s < 1 or s > ALL for s in states)
            or any(later & ~earlier for earlier, later in zip(states, states[1:]))):
        raise ValueError("A future must remain possible until unambiguously resolved")
    actual = states[-1]
    certain = 5*(DAY-states.index(actual))
    conditional = None
    if actual != KEEP:
        conditional = 5*(DAY-next(i for i, m in enumerate(states) if m & EDIT == actual))
        if conditional < certain or certain > (10 if actual == UP else 140):
            raise ValueError("An edit cannot be forced this early")
    return Clock(DIRECTION[actual], certain, conditional, tuple(states[DAY-m//5] for m in LEADS))
