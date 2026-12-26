"""Independently recover the causal TA-07 observation vector from archived rows and past choices."""
from math import floor

NOW = ("sensor", "announced", "rescued")
RECENT = ("valid", "min", "max", "mean", "under80", "over180", "rescues", "stopped")
EPISODE = ("grams", "level", "peak", "late_min", "late_mean", "under80", "rescues", "stopped", "final")
FEATURES = (*NOW, "prior_factor", "prior_uncertainty", "trend30",
            *(f"{period}_{name}" for period in ("two", "twelve") for name in RECENT),
            "count", *(f"{period}_{name}" for period in ("recent", "pooled") for name in EPISODE))


def average(values):
    return sum(values)//len(values) if values else 0


def available(rows):
    return [row["cgm"] for row in rows if row["cgm"] is not None]


def window(rows, first, left, right):
    selected = rows[left:right]
    obs = available(selected)
    # Quittances are observable on the following tick, except across a profile reset.
    stopped = sum(r["rate"] == 0 for r in rows[max(first, left-1):right-1])
    return [len(obs), min(obs, default=0), max(obs, default=0), average(obs),
            sum(g < 80 for g in obs), sum(g > 180 for g in obs),
            sum(r["rescue"] > 0 for r in selected), stopped]


def episode(rows, first, last, action):
    follow = rows[first+1:last+1]
    obs = available(follow)
    if len(follow) < 42 or 10*len(obs) < 9*len(follow):
        return None
    if not 0 <= action <= 3:
        raise ValueError("Unrecognised past action")
    late = available(follow[24:])
    return [floor(rows[first]["reported"]+0.5), action, max(available(follow[:24])), min(late),
            average(late), sum(g < 80 for g in obs), sum(r["rescue"] > 0 for r in follow),
            sum(r["rate"] == 0 for r in rows[first:last]), obs[-1]]


def recover(rows, actions):
    """Yield the pre-action features paired to each announcement step. Never read a subsequent row."""
    start = 0
    episodes = []
    previous = None
    for t, r in enumerate(rows):
        if r["step"] != t:
            raise ValueError("Input steps must be consecutive")
        if t and rows[t-1]["scale"] != r["scale"]:
            start = t
            previous = None
            episodes.clear()
        if r["reported"] <= 0:
            continue
        if previous is not None:
            data = episode(rows, previous, min(t, previous+60), actions[previous])
            if data:
                episodes = [*episodes[-4:], data]
        before = rows[t-1] if t > start else None
        a = rows[t-6]["cgm"] if t-start >= 6 else None
        b = r["cgm"]
        recent = episodes[-1] if episodes else [0]*len(EPISODE)
        vector = [b or 0, floor(r["reported"]+0.5), int(r["rescue"] > 0),
                  floor(1000*before["factor"]+0.5) if before else 1000,
                  floor(1000*before["uncertainty"]+0.5) if before else 0,
                  -999 if a is None or b is None else b-a]
        for slots in (24, 144):
            vector += window(rows, start, max(start, t-slots+1), t+1)
        vector += [len(episodes)] + recent
        vector += [average(x) for x in zip(*episodes, recent, strict=True)]
        if len(vector) != len(FEATURES) or any(type(x) is not int for x in vector):
            raise ValueError("Incomplete pre-action features")
        yield t, vector
        previous = t
