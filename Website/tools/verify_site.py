"""Verify the checked-in project site. Do not generate any files or start simulations."""
from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys

from alternatives import ARMS, AVAILABLE as COMPARISONS
from assignments import COHORTS, AVAILABLE as ASSIGNMENTS
from challenges import PLANS, AVAILABLE as CHALLENGES
from curves import FAMILIES
from files import DEST, ROOT, SITE, read, require, sha
from outcomes import DESTINATION as LEDGER
from standalone import SCRIPTS

HERE = SITE/"tools"
PAGE = ROOT/"TrioAdapt.html"
KNOWN = ("study", "assignments", "challenges", "grid", "recovery", "alternatives")
STEPS = ("study", "assignments", "challenges", "rule_grid", "recovery", "alternatives", "outcomes")


def inventory(groups, complete):
    gaps = {}
    for name, (available, planned) in groups.items():
        seen = set(available)
        require(available and len(seen) == len(available), name+": duplicate or absent groups")
        require(seen.issubset(planned), name+": unknown group")
        missing = sorted(set(planned) - seen)
        if missing:
            gaps[name] = missing
    require(not complete or not gaps, "Further groups expected: "+str(gaps))
    return gaps


def plan(data, scripts, complete=False):
    """Check independent projections separately. A study without a curve still needs its table."""
    names = {path.stem for path in data}
    groups = tuple(name for name in FAMILIES if name in names)
    require(names == set(KNOWN).union(groups), "Unknown or missing projection")
    loaded = [name for name in scripts if name.startswith("data/")]
    require(sorted(loaded) == sorted("data/"+n+".js" for n in names), "Script list differs from projections")
    gaps = inventory({
        "curves": (groups, FAMILIES),
        "comparisons": (COMPARISONS, ARMS),
        "challenges": (CHALLENGES, PLANS),
        "assignments": (ASSIGNMENTS, COHORTS),
    }, complete)
    if complete:
        require(sum(FAMILIES[name][2] for name in groups)==1016 and
                sum(FAMILIES[name][3] for name in groups)==96, "Unexpected curve inventory")
    return groups, gaps


def fingerprints():
    paths = [PAGE, LEDGER, *(p for p in SITE.rglob("*") if p.is_file() and "__pycache__" not in p.parts)]
    return {p.relative_to(ROOT):sha(read(p)) for p in paths}


def run(args):
    print(" ".join(str(a) for a in args), flush=True)
    subprocess.run(args,cwd=ROOT,check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--complete",action="store_true",help="Require every planned projection")
    parser.add_argument("--render",action="store_true",help="Exercise the source page and the offline HTML in Chromium")
    parser.add_argument("--axe",type=Path,help="Local axe-core script for both browser checks")
    parser.add_argument("--browser",type=Path,help="Local Chromium path")
    args = parser.parse_args()
    if not args.render and (args.axe or args.browser):
        parser.error("--axe and --browser require --render")
    before = fingerprints()
    groups, gaps = plan(DEST.glob("*.js"),SCRIPTS.findall(read(SITE/"index.html").decode()),args.complete)
    for name, missing in gaps.items():
        print(name,"not yet in site:",", ".join(missing),flush=True)
    py = [sys.executable,"-B"]
    run([*py,HERE/"curves.py",*groups])
    for step in STEPS:
        run([*py,HERE/(step+".py")])
    run([*py,"-m","unittest","discover","-s",HERE,"-p","test_*.py"])
    run(["node",HERE/"test_pair.cjs",*groups])
    run(["node",HERE/"test_windows.cjs"])
    run([*py,HERE/"standalone.py","--output",PAGE,"--verify"])
    if args.render:
        options = []
        if args.browser:
            options.extend(["--browser",args.browser.resolve(strict=True)])
        if args.axe:
            options.extend(["--axe",args.axe.resolve(strict=True)])
        run([*py,HERE/"browser_checks.py",*options])
        run([*py,HERE/"browser_checks.py",*options,"--offline",PAGE])
    require(fingerprints() == before,"Website changed during verification")
    print("Verified",len(groups),"curve groups,",sum(FAMILIES[name][2] for name in groups),
          "pairs,",sum(FAMILIES[name][3] for name in groups),"app packs. HTML SHA-256",before[PAGE.relative_to(ROOT)])


if __name__ == "__main__":
    main()
