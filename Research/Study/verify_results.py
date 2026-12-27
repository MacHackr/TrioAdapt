"""Repository-only checks for published TrioAdapt study data. No network, app or local simulation cache."""
from __future__ import annotations

import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import re

from analyze import RESULTS, compare, dataset
from fork_runner import publish
from profile_records import GROUPS as EIGHT
from profile_sensitivity import run as profile_check
from reference_index import BASELINE, NAME as REFERENCE, inventory, seal as reference_seal

NAME = "ResultsIndex.json"
REGULAR = ("primary", "transfer", "validation", "settings", "stress", "model")
MEALS = ("primary", "transfer", "validation", "coordination", "stress")
VARIANTS = ("logarithmic", "sigmoid")
HEX = re.compile(r"[0-9a-f]{64}")


def content(path):
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"{path}: expected an ordinary published file")
    return path.read_bytes()


def checksum(path):
    return sha256(content(path)).hexdigest()


def unique(entries):
    data = {}
    for key, value in entries:
        if key in data:
            raise ValueError(f"Duplicate JSON field {key!r}")
        data[key] = value
    return data


def documents(root):
    """Include all scientific outputs. Textual interpretation may be edited separately."""
    if root.is_symlink() or not root.is_dir():
        raise ValueError("An ordinary results directory is required")
    files = {}
    for path in sorted(root.rglob("*")):
        if path.is_symlink():
            raise ValueError(f"Unexpected symlink {path}")
        if path.is_dir() or path.suffix == ".md" or path == root/NAME:
            continue
        relative = path.relative_to(root).as_posix()
        original = re.fullmatch(r"Originals/[a-z]+-(?:trio|logarithmic|sigmoid)/[0-9]{3}\.tar\.xz", relative)
        if path.suffix not in (".csv", ".gz", ".json") and not original:
            raise ValueError(f"{path}: unexpected data type")
        files[relative] = checksum(path)
    return files


def links(root, files):
    """Verify local output receipts without resolving any path supplied by a JSON file."""
    manifests = checked = 0
    for label in files:
        p = Path(label)
        if p.suffix != ".json":
            continue
        doc = json.loads(content(root/label), object_pairs_hook=unique)
        if not isinstance(doc, dict) or "outputs" not in doc:
            continue
        outputs = doc["outputs"]
        if not isinstance(outputs, dict) or not outputs:
            raise ValueError(f"{label}: malformed result receipt")
        manifests += 1
        for key, expected in outputs.items():
            if (not key or "/" in key or "\\" in key or key in (".", "..")
                    or not isinstance(expected, str) or not HEX.fullmatch(expected)):
                raise ValueError(f"{label}: invalid output name or fingerprint")
            name = p.stem+"-"+key if p.parent == Path("TA16") else key
            target = (p.parent/name).as_posix()
            if files.get(target) != expected:
                raise ValueError(f"{label}: missing or changed {target}")
            checked += 1
    return manifests, checked


def pairs(status):
    """Complete input matrices determine the comparisons expected under Results/Analysis."""
    final = {(g["plan"], g["arm"]) for g in status["groups"] if g["state"] == "complete"}
    regular = [(p, "adapt", "ablation") for p in REGULAR]
    regular += [(p, "combined", "adapt") for p in REGULAR]
    regular += [("validation", a, "adapt") for a in ("calibrated", "reversible")]
    regular.append(("validation", "combined", "ablation"))
    regular += [(p, "memory", a) for p in MEALS for a in ("combined", "current", "constant")]
    if ("pilot", "trio") in final:
        regular.append(("pilot", "adapt", "trio"))
    for p in (*REGULAR, "coordination"):
        if (p, "trio") not in final:
            continue
        if p in REGULAR:
            regular.append((p, "adapt", "trio"))
        regular.append((p, "combined", "trio"))
        if p in MEALS:
            regular.append((p, "memory", "trio"))
    regular += [("primary", "adapt", arm) for arm in VARIANTS if ("primary", arm) in final]
    return regular


def stem(plan, left, right):
    return f"{plan}{'' if left == 'adapt' else '-'+left}-vs-{right}"


def reproduce(plan, left, right, root=RESULTS):
    values = dataset(plan, right, root, left)
    rows, report = compare(plan, values, left, right)
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    expected = {".csv": stream.getvalue().encode(),
                ".json": (json.dumps(report, indent=2, allow_nan=False, sort_keys=True)+"\n").encode()}
    for suffix, blob in expected.items():
        path = root/"Analysis"/(stem(plan, left, right)+suffix)
        if content(path) != blob:
            raise ValueError(f"{path}: full reanalysis differs")
    return len(rows)


def available(status, files, strict):
    expected = {stem(*key): key for key in pairs(status)}
    names = {p[len("Analysis/"):] for p in files if p.startswith("Analysis/")}
    present = {name[:-5] for name in names if name.endswith(".json")}
    if names != {base+ext for base in present for ext in (".csv", ".json")}:
        raise ValueError("The paired-analysis archive contains an unmatched report")
    if set(present)-set(expected):
        raise ValueError(f"Reports have no planned complete paired input: {sorted(present-set(expected))}")
    missing = expected.keys()-present
    if missing and strict:
        raise ValueError(f"Unpublished paired reports: {sorted(missing)}")
    if missing:
        print(f"{len(missing)} Vergleichsberichte zu vollständigen Gruppen noch ausstehend.", flush=True)
    return [expected[name] for name in sorted(present)]


def audits(status, files, strict):
    required = [(p, "controllers") for p in EIGHT]
    complete = {(g["plan"], g["arm"]) for g in status["groups"] if g["state"] == "complete"}
    required.extend((p, "trio") for p in EIGHT if (p, "trio") in complete)
    if all(("primary", a) in complete for a in VARIANTS):
        required.append(("primary", "dynamic"))
    existing = [(p, s) for p, s in required if f"TA19/{p}-{s}.json" in files]
    if strict and existing != required:
        raise ValueError("The complete profile-weight audit is absent")
    return existing


def sealed(root, files, info, create=False):
    if any(".partial." in name for name in files):
        raise ValueError("Partial inputs cannot enter the final archive")
    if REFERENCE not in files:
        raise ValueError(f"First publish {REFERENCE}")
    data = dict(format=1, baseline=BASELINE, counts=info, files=files)
    raw = (json.dumps(data, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()
    if create:
        publish(root, NAME, raw)
    if content(root/NAME) != raw:
        raise ValueError("The study data differ from the final results index")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true", help="Require the complete sealed release")
    parser.add_argument("--seal", action="store_true", help="First publication of the final results index")
    parser.add_argument("--profiles", action="store_true", help="Independently reconstruct the 14 common criteria")
    parser.add_argument("--reports", action="store_true", help="Recompute all CSV and JSON files in Analysis")
    args = parser.parse_args()
    strict = args.strict or args.seal or (RESULTS/NAME).exists()
    status = inventory(strict=strict)
    reference_seal(status, RESULTS)
    files = documents(RESULTS)
    manifests, checked = links(RESULTS, files)
    paired = available(status, files, strict)
    weights = audits(status, files, strict)
    totals = status["totals"]
    info = dict(files=len(files), manifests=manifests, outputs=checked, comparisons=len(paired),
                weight_groups=len(weights), **totals)
    print(f"{len(files)} Dateien · {checked} Ausgaben in {manifests} Manifesten · "
          f"{totals['recorded']}/{totals['planned']} Referenzverläufe · {totals['packs']} iPhone-Pakete", flush=True)
    if strict and not args.seal:
        sealed(RESULTS, files, info)
    if args.profiles or args.seal:
        for plan, stage in weights:
            profile_check(plan, stage)
    if args.reports or args.seal:
        n = 0
        for i, key in enumerate(paired, 1):
            n += reproduce(*key)
            print(f"{i}/{len(paired)} · {stem(*key)} · {n} Kennzahlen geprüft", flush=True)
    if files != documents(RESULTS):
        raise ValueError("Study files changed during this verification. Repeat on a single snapshot.")
    if args.seal:
        sealed(RESULTS, files, info, create=True)
    print("Vollständiger Archivstand geprüft." if strict else "Zwischenstand geprüft. Keine Vollständigkeitszusage.")


if __name__ == "__main__":
    main()
