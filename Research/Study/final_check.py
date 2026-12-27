"""Audit one offline snapshot. Never run a controller or update an archive from here."""
from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from functools import partial
from hashlib import sha256
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
DATA = HERE.parent/"Results"
ASSETS = (ROOT/"Trio/Resources/TrioAdapt", ROOT/"Trio/Resources/TrioAdaptPlasma",
          ROOT/"Research/Support/ReplayHarness/records")
COHORTS = ("primary", "transfer", "validation", "coordination", "offset")
MAIN = COHORTS[:4]
DIRECT = ("primary", "transfer", "stress")
FORECASTS = ("freshS", "freshH")
SEALS = ("ReferenceIndex.json", "ResultsIndex.json")


def snapshot(data=DATA, assets=ASSETS):
    """Include the two final indexes, both iPhone resources and fresh app-code records in the guard."""
    hashes = {}
    for folder in (data, *assets):
        if folder.is_symlink() or not folder.is_dir():
            raise ValueError(f"{folder}: missing or indirect folder")
        for path in sorted(folder.rglob("*")):
            if path.is_symlink():
                raise ValueError(f"{path}: unexpected symlink")
            if path.is_dir() or path.suffix == ".md":
                continue
            if not path.is_file() or ".partial." in path.name:
                raise ValueError(f"{path}: incomplete or invalid archive")
            hashes[path] = sha256(path.read_bytes()).digest()
    if any((data/name) not in hashes for name in SEALS):
        raise ValueError("Both sealed result indexes are required")
    return hashes


def check(script, *args):
    print("·", script, *args, flush=True)
    env = {**os.environ, "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1"}
    subprocess.run([sys.executable, "-B", "-u", HERE/(script+".py"), *args],
                   cwd=ROOT, env=env, check=True)


def validate_copy(generated, existing, stems):
    names = {name+ext for name in stems for ext in (".csv", ".json")}
    if not names or {p.name for p in generated.iterdir()} != names:
        raise ValueError(f"Unexpected output set for {existing}")
    for name in sorted(names):
        a, b = generated/name, existing/name
        if a.is_symlink() or b.is_symlink() or a.read_bytes() != b.read_bytes():
            raise ValueError(f"{b}: differing reproduced output")


def temporary_reports():
    """Earlier analysis programs always write. Give them a private destination and compare it."""
    for original in (False, True):
        extra = ["--trio"] if original else []
        with TemporaryDirectory() as work:
            folder = Path(work)
            plans = ("cadence", "cadence-primary", "cadence-transfer")
            for plan in plans:
                check("cadence_report", plan, *extra, "--output", folder)
            tag = "-reference" if original else "-predictive"
            validate_copy(folder, DATA/"TA05", [p+tag for p in plans])
        for script, source in [("notice_report", "TA09"), ("timing_report", "TA09/Timing")]:
            with TemporaryDirectory() as work:
                folder = Path(work)
                check(script, "--plans", *MAIN, *extra, "--output", folder)
                tag = "-trio" if original else "-schedules"
                validate_copy(folder, DATA/source, [p+tag for p in MAIN])


def paired_reports():
    """Recheck paired summaries, trajectories and branch certificates, including the TA-27 clocks."""
    check("offset_analysis")
    check("offset_analysis", "--trio")
    check("schedule_analysis", *COHORTS)
    check("schedule_analysis", "primary", "--dynamic")
    for mode, plans in (("controllers", COHORTS), ("trio", COHORTS), ("dynamic", ("primary",))):
        for report in ("paired_analysis", "joint_analysis", "actuation_verify", "certainty_analysis"):
            check(report, *plans, "--stage", mode)
    check("deferral_analysis", "test", *COHORTS)
    check("deferral_analysis", *COHORTS, "--trio")
    check("factor_verify", *COHORTS, "stress")
    check("factor_verify", *COHORTS, "stress", "--trio")
    for target in ("own", "trio"):
        check("first_review_report", *COHORTS, "--target", target)
    check("review_checks", "all")
    check("review_sensitivity", "all")
    check("learning_report", "all")
    check("stable_report", "all")
    check("rule_report")
    check("assignment_report", "all")
    check("assignment_bounds", "all")
    check("signal_report", "all")
    check("return_report", "all")


def learning_reports():
    """Use published prediction records. Exact raw decision searches need the separate study caches."""
    for original in (False, True):
        # The TA-10c programs verify the frozen response, momentary choices, hashes and loss tables.
        extra = ["--trio"] if original else []
        check("regime_contrasts", *MAIN, "stress", "settings", "model", *extra)
    for prefix, historical in (("pool", DIRECT[:2]), ("band", DIRECT)):
        check(prefix+"_runner", "pilot", "--verify")
        for plan in FORECASTS+historical:
            check(prefix+"_analysis", plan)
        for plan in historical:
            check(prefix+"_analysis", plan, "--trio")


def run_sections(sections, jobs):
    # Workers launch read-only scripts. A legacy writer runs only with a private destination.
    if jobs == 1:
        for section in sections:
            section()
        return
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        pending = [pool.submit(section) for section in sections]
        try:
            for task in as_completed(pending):
                task.result()
        finally:
            # Running subprocesses keep their temporary folders until the worker has joined.
            for task in pending:
                task.cancel()


def audit(section, jobs=1):
    if jobs not in (1, 2, 3, 4):
        raise ValueError("Choose one to four independent checks")
    before = snapshot()
    sections = []
    # verify_results also checks the strict reference inventory and its complete receipt.
    if section == "quick":
        check("verify_results", "--strict")
    else:
        check("verify_results", "--strict", "--profiles", "--reports")
        sections.append(partial(check, "original_archive", "check", "all", *(["--rescore"] if section == "all" else [])))
    if section == "all":
        sections.append(partial(check, "original_projections", "all"))
    if section in ("pairs", "all"):
        sections.append(paired_reports)
    if section in ("learning", "all"):
        sections.append(learning_reports)
    if section in ("pairs", "all"):
        sections.append(temporary_reports)
    sections.extend(partial(check, name, "all") for name in ("exposure", "app_plasma", "clock_report"))
    sections.append(partial(check, "../Support/phone_replay", "check"))
    # Validate both indexes before dispatch. The final snapshot is taken only after all checks return.
    run_sections(sections, jobs)
    if snapshot() != before:
        raise ValueError("Changed evidence. Repeat on an immutable snapshot")
    print(f"Geprüft · {section} · {len(before)} unveränderte Datendateien einschließlich beider Verzeichnisse.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scope", default="standard", choices=("quick", "standard", "pairs", "learning", "all"))
    parser.add_argument("--jobs", type=int, default=1, choices=range(1, 5),
                        help="After the index checks, run up to this many independent subprocesses")
    args = parser.parse_args()
    audit(args.scope, args.jobs)
