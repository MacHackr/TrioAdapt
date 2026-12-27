"""TA-23. Count what the observed feedback histories identify. Only complete synthetic days."""
from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from typing import NamedTuple

from metrics import DAY
from necessity import FULL, MASKS, SLOTS, loss_vector, validate_vector


class Day(NamedTuple):
    low: int
    very: int
    high: int


class Rule(NamedTuple):
    low: int
    very: int
    high: int
    max_low: int

    def request(self, day: Day) -> int:
        if day.low >= self.low or day.very >= self.very:
            return -1
        if day.high >= self.high and day.low <= self.max_low:
            return 1
        return 0

    @property
    def key(self):
        return "_".join(str(v) for v in self)

    @property
    def shifts(self):
        return sum(a != b for a, b in zip(self, STANDARD, strict=True))


STANDARD = Rule(12, 3, 73, 2)
RULES = dict(standard=STANDARD, strict=Rule(6, 3, 58, 2), lenient=Rule(18, 3, 87, 2))
GRID = tuple(Rule(*(v + d for v, d in zip(STANDARD, delta, strict=True)))
             for delta in product((-1, 0, 1), repeat=4))
ACTIONS = {1: "+", 0: ".", -1: "-"}
EVENTS = ("up", "down", "stable", "blocked", "limit", "inadequate")


def days(loss):
    validate_vector(loss)
    return tuple(Day(loss[i+1], loss[i+2], loss[i] - loss[i+1]) for i in range(7, 25, 3))


def validate_mask(mask):
    if type(mask) is not int or mask not in MASKS:
        raise ValueError("Invalid calendar")


class State(NamedTuple):
    tenths: int = 10
    locked: bool = False

    def advance(self, request: int, offered: bool):
        if not offered:
            event = "none"
        elif not request:
            event = "stable"
        elif self.locked:
            event = "blocked"
        elif not 7 <= self.tenths + request <= 13:
            event = "limit"
        else:
            return State(self.tenths + request, True), ACTIONS[request], "up" if request > 0 else "down"
        return State(self.tenths, False), ".", event


@dataclass(frozen=True)
class Trace:
    daily: tuple[Day, ...]
    actions: str
    events: tuple[str, ...]
    potential: tuple[str, ...]

    @property
    def executed(self):
        return sum(1 << i for i, a in enumerate(self.actions) if a != ".")

    @property
    def possible(self):
        return sum(1 << i for i, a in enumerate(self.potential) if a in ("up", "down"))


def trace(daily, rule, mask=FULL):
    """Reconstruct decisions for a known history under its own rule only."""
    validate_mask(mask)
    if len(daily) != SLOTS + 1 or any(
        not 0 <= d.very <= d.low <= DAY - d.high <= DAY or any(type(x) is not int for x in d)
        for d in daily
    ):
        raise ValueError("Expected six complete days")
    state, actions, events, potential = State(), "", [], []
    for i, day in enumerate(daily[:-1]):
        request = rule.request(day)
        potential.append(state.advance(request, True)[2])
        state, action, event = state.advance(request, bool(mask & (1 << i)))
        actions += action
        events.append(event)
    return Trace(tuple(daily), actions, tuple(events), tuple(potential))


def archived(row, policy):
    path = trace(days(loss_vector(row)), STANDARD if policy == "fixed" else RULES[policy],
                 0 if policy == "fixed" else FULL)
    if row["edits"] != path.executed.bit_count():
        raise ValueError("Edit total disagrees with observed days")
    for event in EVENTS:
        if row["reviews_" + event] != path.events.count(event):
            raise ValueError(f"Unexplained {event} review count")
    return path


@lru_cache(maxsize=None)
def remaining(state: State, day: int, mask: int) -> int:
    """Maximum further edits if all three directions remain possible on every offered day."""
    if day == SLOTS:
        return 0
    return max(int(action != ".") + remaining(after, day + 1, mask)
               for after, action, _ in (state.advance(d, bool(mask & (1 << day))) for d in (-1, 0, 1)))


@dataclass(frozen=True)
class Interval:
    daily: tuple[Day, ...]  # Only observations before unknown feedback.
    actions: str          # Includes the last identifiable action, even when it leaves the archive.
    lower: int
    upper: int
    first_change: int     # 1..5 after a measured day, 0 if identical to the first supplied archive.

    @property
    def complete(self):
        return len(self.daily) == SLOTS + 1

    def verify(self, actual: Trace):
        if (not actual.actions.startswith(self.actions)
                or actual.daily[:len(self.daily)] != self.daily
                or not self.lower <= actual.executed.bit_count() <= self.upper):
            raise ValueError("Held-out simulation contradicts identified prefix or edit bounds")


def identify(archives, rule, mask=FULL):
    """First archive is the comparison schedule. Never rejoin an abandoned trajectory."""
    validate_mask(mask)
    surviving = tuple(archives)
    if not surviving:
        raise ValueError("Missing source histories")
    base = surviving[0]
    state, actions, observed, changed = State(), "", [], 0
    for i in range(SLOTS + 1):
        today = surviving[0].daily[i]
        if any(other.daily[i] != today for other in surviving[1:]):
            raise ValueError("Different daily counts after identical actions")
        observed.append(today)
        if i == SLOTS:
            break
        state, action, _ = state.advance(rule.request(today), bool(mask & (1 << i)))
        actions += action
        if action != base.actions[i] and not changed:
            changed = i + 1
        surviving = tuple(t for t in surviving if t.actions[i] == action)
        if not surviving:
            break
    lower = sum(a != "." for a in actions)
    return Interval(tuple(observed), actions, lower, lower + remaining(state, len(actions), mask), changed)


def status(lower, upper):
    if lower > upper:
        raise ValueError("Reversed difference bounds")
    if upper < 0:
        return "guaranteed"
    if lower >= 0:
        return "excluded"
    return "undetermined"


def both(up, down):
    if "excluded" in (up, down):
        return "excluded"
    return "guaranteed" if up == down == "guaranteed" else "undetermined"
