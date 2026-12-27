"""Reproduce the two short-notice hybrid reviews observed in TA-09b on the same initial path."""
from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from campaign import BUILD
from fork_runner import publish
from metrics import Case, DAY, START, parse
from notice import digest
from prefix import HEADER
from review_bound import OUTPUT, model
from sensor_runner import unpack
from timing_audit import appointment, audit
from timing_runner import ANCHOR, manifest
from notice_runner import controls


def example(work):
    summary = json.loads((OUTPUT/"transfer-manifest.json").read_bytes())
    events = OUTPUT/"transfer-events.csv"
    results = OUTPUT/"transfer-trials.csv"
    expected = manifest("transfer", ANCHOR)
    if summary != dict(**expected, events_sha256=digest(events.read_bytes()), trials_sha256=digest(results.read_bytes()),
                      runs=320):
        raise ValueError("Unexpected underlying data")
    with events.open(newline="") as stream:
        items = [r for r in csv.DictReader(stream) if r["policy"] == "hybrid" and r["invitation"] == "short"]
    if [(r["arm"], r["subject"], r["seed"], r["scenario"], r["day"], r["actual"]) for r in items] != [
            ("combined", "101", "8101", name, "1", "down") for name in ("down", "pulseDown")]:
        raise ValueError("Additional late cases or a different comparison")
    ranks, _ = model()
    daily = controls("transfer")[0]
    traces = []
    for item in items:
        case = Case("combined", 101, 8101, item["scenario"], "standard")
        data, info = unpack((work/"transfer"/(case.key+".gz")).read_bytes())
        audit(ranks, case, data, info, daily[case])
        raw = HEADER+data.split(HEADER)[2]
        traces.append([r["cgm"] for r in parse(raw)[START:START+DAY]])
    if traces[0] != traces[1]:
        raise ValueError("These histories must agree before the reversal")
    tape = traces[0]
    decision = appointment(ranks, "hybrid", 1, False, tape)
    if (decision["invitation"] != "short" or decision["proposal"]["prior"]["forecast"]
            or decision["directions"] != 1):
        raise ValueError("Wrong late-check example")
    diagnostic = []
    for stop in (216, 286, 288):
        known = tape[:stop]
        diagnostic.append(dict(observed=stop, minimum=min(known), under70=sum(x < 70 for x in known),
                               under54=sum(x < 54 for x in known), over180=sum(x > 180 for x in known)))
    return dict(subject=101, seed=8101, day=1, arm="combined", plan="hybrid", ticks=tape, decision=decision,
                cases=["down", "pulseDown"], summaries=diagnostic, actual="down", events_sha256=summary["events_sha256"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=BUILD/"timing")
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    result = example(args.cache)
    data = (json.dumps(result, indent=2, sort_keys=True)+"\n").encode()
    if args.write:
        publish(OUTPUT, "short.json", data)
    if data != (OUTPUT/"short.json").read_bytes():
        raise ValueError("The archived example has changed")
    print("Both cases verified", result["summaries"])
