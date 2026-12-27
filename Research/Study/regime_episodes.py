"""Case-level response and post-pulse windows on TA-10b trajectories, including the reference policies."""
from __future__ import annotations

import numpy as np

from metrics import DAY, LENGTH
from regime_audit import STEPS
from regime_tracking import timing


def post_window(d):
    if d["shape"] not in ("pulse", "separated"):
        return 0, 0
    start = d["onset"] + d["duration"]
    stop = min(start + DAY, LENGTH)
    if d["shape"] == "separated":
        stop = min(stop, start+d["separation"])
    if not start < stop:
        raise ValueError("Invalid post-pulse interval")
    return start, stop


def episode(rows, d, summary):
    result = {k: summary[k] for k in ("subject", "seed", "arm", "index", "meal", "review")}
    result.update({k: d[k] for k in ("shape", "signal", "change", "onset", "duration", "separation")})
    if len(rows) != LENGTH:
        raise ValueError("Incomplete history")
    signal = np.log(np.array([rows[i]["factor"] for i in STEPS]))
    if not np.all(np.isfinite(signal)):
        raise ValueError("Invalid feedback signal")
    # Edits change the reference point. Never count them as autonomous shifts.
    movement = timing(d, signal)
    result.update({k: v if summary["review"] == "fixed" else None for k, v in movement.items()})
    start, stop = post_window(d)
    source = rows[start:stop]
    values = [r["cgm"] for r in source if r["cgm"] is not None]
    if source and not values:
        raise ValueError("No support after the pulse")
    result.update(postStart=start, postEnd=stop, observed=len(values), plasma=len(source),
                  postRescues=sum(r["rescue"] > 0 for r in source),
                  postEdits=sum(r["review"] in ("up", "down") for r in source))
    for label, sequence in (("sensor", values), ("plasma", [r["plasma"] for r in source])):
        result[label+"In"] = sum(70 <= x <= 180 for x in sequence)
        result[label+"Low"] = sum(x < 70 for x in sequence)
        result[label+"VeryLow"] = sum(x < 54 for x in sequence)
    return result
