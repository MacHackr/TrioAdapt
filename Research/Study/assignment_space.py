"""TA-26. Enumerate whole-profile choices and keep outcome-blind folds separate."""
from __future__ import annotations

from itertools import product
from math import comb

import numpy as np

from assignment_records import EDITS, FIELDS, MODEL, PULSE_EDITS, RESCUES, RETURN, SENSOR, STABLE


def positions(keys):
    return [FIELDS.index(key) for key in keys]


G = positions(SENSOR)
M = positions(MODEL+RESCUES)
E = positions(EDITS)
S, = positions(STABLE)
P = positions(RETURN+PULSE_EDITS)
R = positions(RESCUES)
T = positions([key for key in SENSOR if key[-1] == "tir"])
COUNTS = ("draws", "sensor", "fewer", "main", "main_each_profile", "main_model",
          "main_stable", "main_return", "main_all")
EXTREMES = ("best_times_if_fewer", "best_min_saving_if_main")
MODES = ("profile", "profile_or_trio", "uniform", "uniform_or_trio")


def panel_check(a):
    if (not isinstance(a,np.ndarray) or a.ndim != 4 or a.shape[-1] != len(FIELDS)
            or not 1 <= a.shape[0] <= 8 or not 1 <= a.shape[1] <= 4 or not 2 <= a.shape[2] <= 8
            or a.dtype.kind != "i" or np.any(a[:,:,0,:]) or np.any(a > 1728) or np.any(a < -1728)):
        raise ValueError("Expected bounded, integer, whole-profile differences with Trio first")
    return a.astype(np.int64,copy=False)


def classify(per_profile):
    """Inspection of one choice using additive counts. Positive always denotes a loss."""
    totals = per_profile.sum(axis=0)
    times = int(np.count_nonzero(totals[G] <= 0))
    edits = int(np.count_nonzero(totals[E] < 0))
    main = times == 12 and edits == 2
    each = bool((per_profile[:,G] <= 0).all())
    model = bool((totals[M] <= 0).all())
    extra = bool((totals[E] < totals[S]).all())
    recovery = bool((totals[P] <= 0).all())
    return dict(passed_times=times, passed_edits=edits, main=main,
                each_profile=each, model=model, extra=extra, after_return=recovery,
                strict=main and each and model and extra and recovery)


def halves(data):
    """At most four profiles on one side, with the within-profile flags preserved."""
    n,m,d = data.shape
    choices = np.array(list(product(range(m), repeat=n)),dtype=np.int16).reshape(m**n,n)
    # Range check at entry bounds any full sum by 8*4*1728. Avoid a 16-bit intermediate.
    totals = np.zeros((m**n,d),dtype=np.int32)
    protected = np.ones(m**n,dtype=bool)
    for i in range(n):
        values = data[i,choices[:,i],:]
        totals += values.astype(np.int32)
        protected &= np.all(values[:,G] <= 0,axis=1)
    count = np.count_nonzero(choices,axis=1)
    return [(totals[count == k],protected[count == k]) for k in range(n+1)]


def add_block(row, a, protected_a, b, protected_b):
    """All pairs of left and right half-assignments, with bounded temporary arrays."""
    def total(column):
        return a[:,column,None] + b[:,column]
    missed = np.zeros((len(a),len(b)),dtype=np.int8)
    for key in G:
        missed += (total(key) > 0)
    time_passed = missed == 0
    worst_edits = np.maximum(total(E[0]),total(E[1]))
    fewer = worst_edits < 0
    satisfied = time_passed & fewer
    row["draws"] += missed.size
    row["sensor"] += int(np.count_nonzero(time_passed))
    row["fewer"] += int(np.count_nonzero(fewer))
    row["main"] += int(np.count_nonzero(satisfied))
    if fewer.any():
        row["best_times_if_fewer"] = max(row["best_times_if_fewer"],12-int(missed[fewer].min()))
    if not satisfied.any():
        return
    row["best_min_saving_if_main"] = max(row["best_min_saving_if_main"],-int(worst_edits[satisfied].min()))
    each = protected_a[:,None] & protected_b
    model = satisfied.copy()
    recovery = satisfied.copy()
    for col in M:
        model &= total(col) <= 0
    for col in P:
        recovery &= total(col) <= 0
    extra = worst_edits < total(S)
    row["main_each_profile"] += int(np.count_nonzero(satisfied & each))
    row["main_model"] += int(np.count_nonzero(model))
    row["main_stable"] += int(np.count_nonzero(satisfied & extra))
    row["main_return"] += int(np.count_nonzero(recovery))
    row["main_all"] += int(np.count_nonzero(model & recovery & each & extra))


def census(panel, block=64):
    panel = panel_check(panel)
    if type(block) is not int or not 1 <= block <= 512:
        raise ValueError("Invalid block length")
    n,_,m,_ = panel.shape
    full = panel.sum(axis=1)
    left = halves(full[:n//2])
    right = halves(full[n//2:])
    rows = [dict(k=k,**dict.fromkeys(COUNTS,0),**dict.fromkeys(EXTREMES,-1)) for k in range(n+1)]
    for i,(a,flags_a) in enumerate(left):
        for j,(b,flags_b) in enumerate(right):
            for start in range(0,len(a),block):
                section = slice(start,start+block)
                add_block(rows[i+j],a[section],flags_a[section],b,flags_b)
    for k,row in enumerate(rows):
        if row["draws"] != comb(n,k)*(m-1)**k:
            raise ValueError("Incomplete enumeration")
        for key in EXTREMES:
            if row[key] == -1:
                row[key] = None
    if sum(r["draws"] for r in rows) != m**n or rows[0]["sensor"] != 1 or rows[0]["fewer"]:
        raise ValueError("Incorrect all-Trio check")
    return rows


def rank(values, arm):
    """A fixed priority list. No stable, short pulse, plasma or held-out information."""
    violations = np.maximum(values[G],0)
    return (int(np.count_nonzero(violations)),int(violations.max()),int(violations.sum()),
            int(values[E].max()),int(values[E].sum()),int(values[R].sum()),int(values[T].sum()),arm)


def choose(training, mode):
    if mode not in MODES:
        raise ValueError("Unknown selector")
    n,m,_ = training.shape
    work = training if mode.startswith("profile") else training.sum(axis=0,keepdims=True)
    eligible = range(0 if mode.endswith("_or_trio") else 1,m)
    selected = [min(eligible,key=lambda j:rank(profile[j],j)) for profile in work]
    if len(selected) == 1:
        selected *= n
    return tuple(selected)


def withhold(panel, held, mode):
    panel = panel_check(panel)
    n,seeds,_,_ = panel.shape
    if type(held) is not int or not 0 <= held < seeds or seeds < 2:
        raise ValueError("A distinct training and evaluation start are required")
    # Remove the entire start across all arms before finding any ranks.
    training = np.delete(panel,held,axis=1).sum(axis=1)
    choices = choose(training,mode)
    return choices, panel[np.arange(n),held,choices,:].copy()
