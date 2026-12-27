"""Generate or check TA-17 group summaries using only files tracked by Git."""
from __future__ import annotations

from collections import defaultdict
from itertools import product

from actuation_measure import (COMPONENTS, FOLDER, PERIOD, ROOT, options, save)
from actuation_tables import (axis, clocks, daily, day_row, difference, inspect, summarize)
from fork_runner import table
from paired_contrasts import comparisons
from paired_runner import methods
from paired_tables import cohorts
from paired_time import EVENTS, PULSES
from prefix import sha
from prefix_controls import signature
from prefix_series import encode
from schedule_cases import HERE

SCRIPTS = ("ACTUATION.md", "actuation_measure.py", "actuation_tables.py", "actuation_analysis.py",
           "paired_evidence.py", "paired_tables.py", "paired_contrasts.py", "schedule_cases.py")
STAGES = ("controllers",)
REPORTS = ROOT/"Analysis"
CLOCKS = ("initial_factor", "initial_amount", "factor", "amount", "cgm", "unresolved", "relapse",
          "by1", "by2", "by3")
DAILY = ("total", *COMPONENTS, "met", "opposite", "cancellation")


def gather(plan, stage, source=FOLDER):
    data, proofs = {}, {}
    for step in dict.fromkeys((*STAGES, stage)):
        added, proofs[step] = inspect(plan, step, source)
        if data.keys() & added.keys():
            raise ValueError("Repeated matched histories")
        data.update(added)
    return data, proofs


def group_data(plan, worlds):
    """Build the same profile/seed axis for all methods, retaining start-offset strata."""
    values = {}
    drives = {}
    for arm in sorted({c.arm for c in worlds}):
        rows = {c: v for c,v in worlds.items() if c.arm == arm}
        for label, series in cohorts(plan, rows):
            ids = {}
            for identity, (days, group) in series.items():
                common = group["sources"][0]["invariant"]
                if drives.setdefault(identity, common) != common:
                    raise ValueError("Controllers were tested with different external stimuli")
                for event in EVENTS:
                    timing = clocks(event, days[event], group)
                    daily_values = [day_row(event, t, d, group) for t,d in enumerate(days[event], 1)]
                    if event in PULSES:
                        sustained = "up" if event == "pulseUp" else "down"
                        parallel, rates = ids[identity, sustained]
                        if (rates[0] != daily_values[0] or
                                any(timing[k] != parallel[k] for k in ("initial_factor", "initial_amount"))):
                            raise ValueError("Unequal first-day measurements")
                    ids[identity, event] = (timing, daily_values)
            values[label, arm] = ids
    if not values:
        raise ValueError("Missing selected groups")
    return values


def subset(group, event):
    return {pair: value for (pair, s), value in group.items() if s == event}


def paired_rows(group):
    return {pair: row for pair, (row, _) in group.items()}


def calendar(group, day):
    return {pair: rows[day-1] for pair, (_, rows) in group.items()}


def profiles(group):
    return sorted({subject for subject, _ in group})


def each_day(s):
    for t in range(1, PERIOD+1):
        after = s in PULSES and t > 1
        yield dict(day=t, phase="return" if after else "change", elapsed=t-int(after))


def outcomes(plan, stage, values):
    out = defaultdict(list)
    active = methods(plan, stage)
    for (cohort, arm), source in values.items():
        if arm not in active:
            continue
        for s in EVENTS:
            group = subset(source, s)
            prefix = dict(cohort=cohort, arm=arm, scenario=s)
            clock = paired_rows(group)
            summary = summarize(list(clock.values()), s in PULSES)
            out["summary"].append(dict(**prefix, phase=axis(s), profiles=len(profiles(group)), **summary))
            for profile in profiles(group):
                members = [r for (i,_), r in clock.items() if i == profile]
                out["profiles"].append(dict(**prefix, subject=profile, phase=axis(s),
                                            **summarize(members, s in PULSES)))
            for date in each_day(s):
                rows = list(calendar(group, date["day"]).values())
                out["daily"].append(dict(**prefix, **date, **daily(rows)))
    labels = sorted({tag for tag, _ in values})
    for (arm, control), label, s in product(comparisons(plan, stage), labels, EVENTS):
        a, b = [subset(values[label, k], s) for k in (arm, control)]
        prefix = dict(cohort=label, arm=arm, control=control, scenario=s, n=len(a), profiles=len(profiles(a)))
        contrasts = difference(paired_rows(a), paired_rows(b), CLOCKS)
        out["effects"].append(dict(**prefix, phase=axis(s), **contrasts))
        for date in each_day(s):
            t = date["day"]
            delta = difference(calendar(a, t), calendar(b, t), DAILY)
            out["contributions"].append(dict(**prefix, **date, **delta))
    return dict(out)


def generate(plan, stage, source=FOLDER):
    inputs = {f: signature(HERE/f) for f in SCRIPTS}
    worlds, proofs = gather(plan, stage, source)
    values = group_data(plan, worlds)
    rows = outcomes(plan, stage, values)
    stem = plan+"-"+stage
    if (set(rows) != {"summary","daily","profiles","effects","contributions"}
            or any(not r or not all(tuple(v) == tuple(r[0]) for v in r) for r in rows.values())):
        raise ValueError("Incomplete report or column order")
    files = {"-"+name+".csv": table(content) for name, content in rows.items()}
    if (inputs != {f: signature(HERE/f) for f in SCRIPTS} or
            proofs != {s:signature(source/(plan+"-"+s+".json")) for s in proofs}):
        raise ValueError("Source changed during analysis")
    files[".json"] = encode(dict(plan=plan, stage=stage, arms=list(methods(plan, stage)),
                                 pairs=comparisons(plan, stage), inputs=inputs, measurements=proofs,
                                 rows={k:len(v) for k, v in rows.items()},
                                 outputs={stem+k:sha(v) for k, v in files.items()}))
    return files


if __name__ == "__main__":
    args = options().parse_args()
    for current in args.plans:
        files = generate(current, args.stage)
        save(REPORTS, current+"-"+args.stage, files, args.write)
        print(current, args.stage, len(files)-1, "paired tables verified", flush=True)
