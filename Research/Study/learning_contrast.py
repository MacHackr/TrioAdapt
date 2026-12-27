"""TA-25. Exact contrasts, separately for every event and matched stable control."""
from __future__ import annotations

from collections import Counter, defaultdict

from inference import count_at, INTERVALS
from metrics import DAY

ARMS = ("adapt", "ablation", "trio")
EVENTS = ("up", "down", "pulseUp", "pulseDown")
POLICIES = ("fixed", "standard")
PAIRS = {"learning": ("adapt", "ablation"), "other": ("ablation", "trio"), "whole": ("adapt", "trio")}
COMPONENTS = ("stable", "extra", "observed")
KEY = ("plan", "scenario", "policy", "day", "metric")
SIGNALS = ("target_min", "low70_min", "low54_min", "high180_min")
TOTAL = (*SIGNALS, *("model_"+s for s in SIGNALS), "rescues", "edits")
WINDOWS = tuple((i, metric) for i in range(7) for metric in (SIGNALS if i else TOTAL))


def require(condition, label):
    if not condition:
        raise ValueError(label)


def measurements(row):
    """Integer minutes, including the complement, independently reconciled across days."""
    result = {}
    for i in range(7):
        n = DAY if i else INTERVALS
        prefix = f"d{i}_" if i else ""
        for model in (False, True) if not i else (False,):
            tag = "plasma_" if model else prefix
            key = "model_" if model else ""
            t, low, very = (count_at(row[tag+name], n) for name in ("tir", "tbr70", "tbr54"))
            high = n - t - low
            require(very <= low and high >= 0, "Inconsistent overlapping glucose ranges")
            for metric, count in zip(SIGNALS, (t, low, very, high), strict=True):
                result[i, key+metric] = count*5
            if not i:
                require(high == count_at(row[tag+"tar180"], n), "Inconsistent whole high time")
    for field in ("rescues", "edits"):
        x = row[field]
        require(type(x) in (float, int) and x >= 0 and int(x) == x, "Invalid action count")
        result[0, field] = int(x)
    for metric in SIGNALS:
        require(sum(result[i, metric] for i in range(1, 7)) == result[0, metric], "Days do not sum to six-day total")
    require(result.keys() == set(WINDOWS), "Inconsistent endpoint set")
    return result


def contrasts(event, stable):
    """Exact six-world identity. A positive interaction can coexist with a negative direct result."""
    for group in (event, stable):
        require(group.keys() == set(ARMS) and all(type(x) is int and x >= 0 for x in group.values()),
                "Expected three complete integer outcomes")
    row = {prefix+"_"+arm: group[arm] for prefix, group in (("event", event), ("control", stable)) for arm in ARMS}
    for label, (a, b) in PAIRS.items():
        observed = event[a]-event[b]
        control = stable[a]-stable[b]
        extra = (event[a]-stable[a]) - (event[b]-stable[b])
        require(control+extra == observed, "Control and event terms disagree")
        row.update({label+"_stable": control, label+"_extra": extra, label+"_observed": observed})
    for part in COMPONENTS:
        require(row["learning_"+part]+row["other_"+part] == row["whole_"+part], "Arms do not reconcile")
    return row


def verify_triplet(rows, controls, proofs):
    """Match external inputs across all six worlds and warm-up only within each controller."""
    require(rows.keys() == controls.keys() == set(ARMS), "Missing control arm")
    require(proofs.keys() == {(arm, event) for arm in ARMS for event in (True, False)}, "Missing TA-13 history")
    require(len({x["invariant"] for x in proofs.values()}) == 1, "Different external inputs")
    for marker, group in ((True, rows), (False, controls)):
        require(len({x["stimuli"] for x in group.values()}) == 1, "Different perturbations between controllers")
        for arm, result in group.items():
            source = proofs[arm, marker]
            require(all(result[name] == source[name] for name in ("sha256", "stimuli")), "Mismatched history")
            require(source["warmup"] == proofs[arm, not marker]["warmup"], "Unequal starting history")


def support(values):
    return sum(x < 0 for x in values), sum(x == 0 for x in values), sum(x > 0 for x in values)


def summarize(rows, repeats):
    grouped = defaultdict(list)
    for item in rows:
        grouped[tuple(item[k] for k in KEY)].append(item)
    summaries, profiles = [], []
    for group, items in grouped.items():
        labels = dict(zip(KEY, group, strict=True))
        units = {(r["subject"], r["seed"]) for r in items}
        cluster = sorted({s for s, _ in units})
        seeds = {k for _, k in units}
        require(len(cluster) == 8 and len(seeds) == repeats and len(items) == len(units) == 8*repeats,
                "Unbalanced, partial or repeated profile blocks")
        for pair in PAIRS:
            for term in COMPONENTS:
                name = pair+"_"+term
                overall = [r[name] for r in items]
                totals = Counter()
                for r in items:
                    totals[r["subject"]] += r[name]
                denominator = (len(cluster)-1)*repeats
                omitted = [sum(overall)-totals[s] for s in cluster]
                require(sum(omitted) == (len(cluster)-1)*sum(overall), "Invalid deletion estimates")
                cn, cz, cp = support(overall)
                pn, pz, pp = support(list(totals.values()))
                summaries.append(dict(**labels, contrast=pair, term=term, cases=len(items), profiles=len(cluster),
                                      total=sum(overall), negative=cn, zero=cz, positive=cp, profiles_negative=pn,
                                      profiles_zero=pz, profiles_positive=pp, omitted_cases=denominator,
                                      omitted_min=min(omitted), omitted_max=max(omitted)))
        for s in cluster:
            entries = [r for r in items if r["subject"] == s]
            counts = {k: sum(r[k] for r in entries) for k in items[0] if k not in (*KEY, "subject", "seed")}
            profiles.append(dict(**labels, subject=s, cases=repeats, **counts))
    return summaries, profiles
