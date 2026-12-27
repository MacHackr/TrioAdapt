"""TA-26. Recreate counts and out-of-start evaluations from committed measurements."""
from __future__ import annotations

import argparse

import numpy as np

from app_plasma import materialize
from assignment_records import (ARMS, FIELDS, ORIENTATION, PLANS, RESULTS, check_homogeneous, digest, groups, panel)
from assignment_space import MODES, census, classify, withhold
from exposure import digest as data_hash, table
from prefix_series import encode


def unorient(entries):
    return {"_".join(field): int(n)*int(direction)
            for field,n,direction in zip(FIELDS,entries,ORIENTATION,strict=True)}


def estimates(values, ids, seeds):
    if values.shape != (len(ids),len(seeds),len(ARMS),len(FIELDS)):
        raise ValueError("Missing or repeated starts")
    if len(set(ids)) != len(ids) or len(set(seeds)) != len(seeds):
        raise ValueError("Repeated identifier")
    selections, tests, changes = [], [], []
    for mode in MODES:
        retained = []
        chosen = []
        for pos,seed in enumerate(seeds):
            winners,observed = withhold(values,pos,mode)
            chosen.append(winners)
            retained.append(observed)
            for subject,option,row in zip(ids,winners,observed,strict=True):
                selections.append(dict(rule=mode,held=seed,subject=subject,arm=ARMS[option],**unorient(row)))
            tests.append(dict(rule=mode,held=seed,pairs=len(ids),**classify(observed),
                              **unorient(observed.sum(axis=0))))
        all_starts = np.sum(retained,axis=0,dtype=np.int64)
        tests.append(dict(rule=mode,held="all",pairs=len(ids)*len(seeds),**classify(all_starts),
                          **unorient(all_starts.sum(axis=0))))
        for subject,picks in zip(ids,zip(*chosen,strict=True),strict=True):
            changes.append(dict(rule=mode,subject=subject,starts=len(seeds),distinct=len(set(picks)),
                                changed=len(set(picks))>1,original=picks.count(0)))
    return selections,tests,changes


def run(plan, write=False, root=RESULTS):
    ids, seeds = groups(plan)
    values, inputs = panel(plan,root)
    homogeneous = check_homogeneous(plan,values,inputs,root)
    by_k = census(values)
    details, folds, changes = estimates(values,ids,seeds)
    if any(digest(root/name) != value for name,value in inputs.items()):
        raise ValueError("Source changed during evaluation")
    outputs = {plan+"-"+name+".csv": table(rows) for name,rows in
               (("counts",by_k),("held",details),("folds",folds),("variation",changes))}
    proof = dict(plan=plan,profiles=list(ids),starts=list(seeds),arms=list(ARMS),homogeneous=homogeneous,
                 assignments=sum(row["draws"] for row in by_k),inputs=inputs,
                 rows={"counts":len(by_k),"held":len(details),"folds":len(folds),"variation":len(changes)},
                 outputs={name:data_hash(data) for name,data in outputs.items()})
    dest = root/"TA26"
    if write:
        dest.mkdir(exist_ok=True)
    for name,data in outputs.items():
        materialize(data,dest/name,write)
    materialize(encode(proof),dest/(plan+".json"),write)
    print(plan, proof["assignments"], "assignments,", len(details), "held profiles,", len(folds),
          "fold summaries verified.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan",choices=(*PLANS,"all"))
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    for plan in PLANS if args.plan == "all" else (args.plan,):
        run(plan,args.write)


if __name__ == "__main__":
    main()
