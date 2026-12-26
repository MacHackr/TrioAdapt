"""TA-05 independent audit of review opportunities. All functions consume synthetic benchmark rows only."""
from dataclasses import dataclass

from metrics import START, DAY, LENGTH, HOUR, exposure

CHECKS = {"fixed": (), "standard": (1, 2, 3, 4, 5), "spaced": (2, 4)}


@dataclass(frozen=True)
class Observer:
    tenths: int = 10
    last: int | None = None

    def inspect(self, tick, past):
        """Return the hypothetical next state, never mutate the received history."""
        if len(past) != DAY or past[0]["step"] != tick - DAY or past[-1]["step"] != tick - 1:
            raise ValueError("A review must see exactly the preceding 24 hours")
        values = [r["cgm"] for r in past if r["cgm"] is not None]
        n = len(values)
        if 10 * n < 9 * DAY:
            return self, "inadequate", "unknown"
        low = 100 * sum(x < 70 for x in values)
        very_low = 100 * sum(x < 54 for x in values)
        high = 100 * sum(x > 180 for x in values)
        if low > 4 * n or very_low > n:
            shift = -1
        elif high > 25 * n and low < n:
            shift = 1
        else:
            return self, "stable", "neither"
        direction = "up" if shift == 1 else "down"
        if self.last is not None and tick - self.last < 2 * DAY:
            return self, "blocked", direction
        if not 7 <= self.tenths + shift <= 13:
            return self, "limit", direction
        return Observer(self.tenths + shift, tick), direction, direction


def audit(rows, policy):
    if policy not in CHECKS or len(rows) != LENGTH:
        raise ValueError("Unexpected policy or trace length")
    observer = Observer()
    events = []
    for tick, sample in enumerate(rows):
        if tick != sample["step"]:
            raise ValueError("Discontinuous timeline")
        event = "none"
        if tick > START and tick % DAY == 0:
            day = (tick - START) // DAY
            after, proposed, direction = observer.inspect(tick, rows[tick-DAY:tick])
            scheduled = day in CHECKS[policy]
            if scheduled:
                observer, event = after, proposed
            following = rows[tick:tick + DAY]
            metrics = exposure([r["cgm"] for r in following])
            events.append(dict(day=day, scheduled=int(scheduled), inspection=proposed, direction=direction,
                               actual=event, actionable_skip=int(not scheduled and proposed in ("up", "down")),
                               next_tir=metrics["tir"], next_tbr70=metrics["tbr70"], next_tbr54=metrics["tbr54"],
                               next_rescues=sum(r["rescue"] > 0 for r in following)))
        if sample["review"] != event or sample["scale"] != observer.tenths / 10:
            raise ValueError(f"{policy}: inconsistent decision or profile at tick {tick}")
    return events


def paired(rows, daily):
    """Match every driver and the causal prefix, including all steps of identical-action pairs."""
    events = audit(rows, "spaced")
    audit(daily, "standard")
    first = None
    for i, (a, b) in enumerate(zip(rows, daily)):
        for field in ("peripheral", "hepatic", "absorption", "grams", "reported", "noise"):
            if a[field] != b[field]:
                raise ValueError(f"Different external input at {i}")
        if (a["cgm"] is None) != (b["cgm"] is None):
            raise ValueError("Different missingness pattern")
        if first is not None:
            continue
        if a["scale"] != b["scale"]:
            if i < START + DAY or i % DAY or any(a[k] != b[k] for k in ("plasma", "cgm", "rescue")):
                raise ValueError("Inconsistent state at first changed review")
            first = (i - START) // HOUR
        elif any(a[k] != b[k] for k in a if k != "review"):
            raise ValueError(f"Different histories without preceding intervention at {i}")
    if len(events) != 5 or sum(r["scheduled"] for r in events) != 2:
        raise ValueError("Unexpected number of opportunities")
    return events, first
