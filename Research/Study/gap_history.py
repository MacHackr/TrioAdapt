"""Post hoc diagnosis of adaptation after the first short interruption in TA-06b."""
import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path
from statistics import median

from analyze import RESULTS
from campaign import BUILD, write_summary
from metrics import DAY, LENGTH, START, timing
from sensor import PLANS, sources, start_clock
from sensor_runner import unpack


def characterize(scenario, clock, factor, missing):
    if len(factor) != LENGTH or len(missing) != LENGTH:
        raise ValueError("Incomplete trajectory")
    expected = [t for t in range(START, LENGTH) if (t-START+clock) % DAY in (25, 26, 27, 169, 170, 171)]
    if [t for t, empty in enumerate(missing) if empty] != expected:
        raise ValueError("The scheduled measurement losses do not match")
    i = expected[0]
    prior = median(factor[START-DAY:START])
    ratios = [x/prior for x in factor[START:]]
    events = timing(scenario, factor[START:], prior)
    hit = events["response_h"]
    post = factor[i-1:]
    changes = [t for t in range(i, LENGTH) if factor[t] != factor[t-1]]
    return {
        "first_missing_min": (i - START)*5,
        "max_consecutive_observations": max(b-a-1 for a, b in zip(expected, expected[1:]+[LENGTH], strict=True)),
        "prior": prior, "before_missing": post[0], "final": post[-1], "after_first_missing_ticks": len(post)-1,
        "changes_after_first_missing": len(changes),
        "last_change_min": (changes[-1]-START)*5 if changes else None,
        "largest_difference": max(abs(x-post[0]) for x in post),
        "response_h": hit, "return_h": events["return_h"], "false_shift": events["false_shift"],
        "hit_confirmed_after_loss": int(hit * 60 > 5*(i-START)) if hit is not None else None,
        "outside_return_band_at_end": int(abs(ratios[-1]-1) > 0.1+1e-12)
    }


def collect(plan, cache, source):
    with source.open(newline="") as stream:
        index = [r for r in csv.DictReader(stream) if r["fault"] == "gap15" and r["route"] in ("10", "11")]
    output = []
    for case in sources(plan):
        raw, data = unpack((cache / plan / (case.key + ".gz")).read_bytes())
        payload = json.loads(data)
        clock = start_clock(case)
        if payload["clock"] != clock:
            raise ValueError("Different simulation clock")
        for route in ("10", "11"):
            ref = index[len(output)]
            if (ref["source_sha256"] != sha256(raw).hexdigest() or ref["diagnostic_sha256"] != sha256(data).hexdigest()
                    or ref["plan"] != plan or ref["arm"] != case.arm or int(ref["subject"]) != case.subject
                    or int(ref["seed"]) != case.seed or ref["scenario"] != case.scenario or ref["route"] != route):
                raise ValueError(f"{case.key}: unpaired evidence")
            row, = [r for r in payload["traces"] if r["fault"] == "gap15" and r["route"] == route]
            fields = characterize(case.scenario, clock, row["factor"], [g is None for g in row["sensor"]])
            response = fields["response_h"] is not None if case.scenario != "stable" else fields["false_shift"]
            if int(response) != int(ref["response"]):
                raise ValueError("The recorded response changed")
            output.append(dict(plan=plan, arm=case.arm, subject=case.subject, seed=case.seed, scenario=case.scenario,
                               route=route, diagnostic_sha256=ref["diagnostic_sha256"], **fields))
    if len(index) != len(output):
        raise ValueError("Missing or repeated route")
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, default=BUILD / "sensor")
    parser.add_argument("--source", type=Path, default=RESULTS / "TA06")
    parser.add_argument("--output", type=Path, default=RESULTS / "TA06")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    records = []
    for plan in PLANS:
        rows = collect(plan, args.cache, args.source / f"sensor-{plan}.csv")
        print(plan, len(rows), "interrupted controllers", flush=True)
        records.extend(rows)
    write_summary(args.output / "gap-history.csv", records)


if __name__ == "__main__":
    main()
