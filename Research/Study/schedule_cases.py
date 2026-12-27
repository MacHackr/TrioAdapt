"""Fixed TA-12 case sets, archived controls and original reference targets."""
from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from analyze import RESULTS, dataset, meal_dataset
from campaign import CADENCE, cases
from inference import load
from metrics import Case
from necessity import loss_vector
from offset_runner import expected

PLANS = ("primary", "transfer", "validation", "coordination", "offset")
BASE = ("adapt", "ablation")
PREVIOUS = ("combined", "memory")
FILTERS = ("regime", "regimeMemory")
DYNAMIC = ("logarithmic", "sigmoid")
PAIRED = {v: k for k, v in CADENCE.items()}
ROOTS = dict(primary="TA01", transfer="TA03", validation="TA04", coordination="TA07", offset="TA11")
HERE = Path(__file__).parent
OUTPUT = RESULTS / "TA12"


def arms(plan):
    if plan not in PLANS:
        raise ValueError("Unsupported schedule group")
    return (*(() if plan == "coordination" else BASE), *PREVIOUS, *FILTERS)


def fixed(plan, methods):
    return [c for c in cases(plan, methods) if c.policy == "fixed"]


def direct_cases():
    return [(plan, Case(arm, s, k, scenario, "fixed")) for plan, s, k, scenario in
            (("primary", 3, 4101, "down"), ("transfer", 101, 8101, "up")) for arm in arms(plan)]


def conditions(plan):
    if plan not in PLANS:
        raise ValueError("Unsupported schedule group")
    return ("offset", "offset-low", "offset-high") if plan == "offset" else (plan,)


def expected_policies(plan, method):
    return ("fixed", "standard", "spaced") if (plan in PAIRED and method in (*BASE, "combined")) else ("fixed", "standard")


def validate_pair(case, data):
    if case.policy != "fixed" or case.option != "nominal":
        raise ValueError("A fixed nominal case is required")
    x, y = data[case], data[replace(case, policy="standard")]
    if x["stimuli"] != y["stimuli"] or x["edits"] != 0:
        raise ValueError(f"{case.key}: incomparable stimulus or unexpected fixed profile change")
    a, b = loss_vector(x), loss_vector(y)
    if not y["edits"]:
        for k in x:
            if k != "sha256" and not k.startswith("reviews_") and x[k] != y[k]:
                raise ValueError(f"{case.key}: difference in {k} without an executed change")
    return a, b, int(y["edits"])


def predictions(plan, root=RESULTS, *, include_new=True):
    methods = arms(plan)
    if plan == "offset":
        complete = load(root/"TA11/predictors.csv", expected())
    else:
        complete = meal_dataset(plan, "memory", "combined", root)
        if plan != "coordination":
            complete.update(dataset(plan, "ablation", root))
        if include_new:
            complete.update(load(root/"TA10/Reference"/(plan+".csv"), cases(plan, FILTERS)))
        if plan in PAIRED:
            complete.update(dataset(PAIRED[plan], "combined", root))
    selected = {}
    if not include_new:
        methods = tuple(m for m in methods if m not in FILTERS)
    for c in fixed(plan, methods):
        validate_pair(c, complete)
        for policy in expected_policies(plan, c.arm):
            key = replace(c, policy=policy)
            if complete[key]["stimuli"] != complete[c]["stimuli"]:
                raise ValueError(f"{key.key}: different exposure under a changed schedule")
            selected[key] = complete[key]
    return selected


def original(plan, root=RESULTS, *, dynamic=False):
    if plan not in PLANS or (dynamic and plan != "primary"):
        raise ValueError("No matching original group")
    values = load(root/ROOTS[plan]/(plan+"-trio.csv"), cases(plan, ["trio"]))
    methods = ("trio", *DYNAMIC) if dynamic else ("trio",)
    for method in methods[1:]:
        values.update(load(root/"TA02"/f"primary-{method}.csv", cases("primary", [method])))
    for c in fixed(plan, methods):
        validate_pair(c, values)
        if values[c]["stimuli"] != values[replace(c, arm="trio")]["stimuli"]:
            raise ValueError("Unpaired dynamic controls")
    return values
