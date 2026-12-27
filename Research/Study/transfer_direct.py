"""Independent historical, single-world TA-03 reference cases before and after the batch experiment."""
import argparse
from dataclasses import asdict
import gzip
from pathlib import Path
from time import monotonic

from campaign import BUILD, cases, run_one
from checkpoint import BINARIES
from fork_runner import publish, table
from metrics import Case, score
from prefix import batch, TZ, sha
from prefix_series import encode

CONTROL = tuple(batch("trio", 101, 8101))
FOLLOWUP = (Case("trio", 104, 8102, "up", "fixed"), Case("trio", 108, 8101, "down", "standard"))
HERE = Path(__file__).parent


def design(binary, followup):
    program = sha(binary.read_bytes())
    if program != BINARIES["TA03"]:
        raise ValueError("The direct controls require the historical TA-03 executable")
    planned = FOLLOWUP if followup else CONTROL
    all_cases = cases("transfer", ["trio"])
    if list(CONTROL) != all_cases[:10] or not set(FOLLOWUP).issubset(all_cases) or set(CONTROL) & set(FOLLOWUP):
        raise ValueError("Changed original design")
    return dict(binary_sha256=program, source_sha256=sha(Path(__file__).read_bytes()),
                protocol_sha256=sha((HERE/"TRANSFER_EXECUTION.md").read_bytes()),
                tz=TZ, cases=[asdict(c) for c in planned])


def controls(root, followup=False, build=False):
    stage = "followup" if followup else "before"
    binary = root/"transfer/trio-study"
    folder = root/"transfer-direct"/stage
    cache = folder/"traces"
    spec = design(binary, followup)
    planned = FOLLOWUP if followup else CONTROL
    if build:
        if followup and not any((root/"transfer-reference/histories").glob("*.audit.json")):
            raise ValueError("The two specified spot checks start only after measurement begins")
        cache.mkdir(parents=True, exist_ok=True)
        if not (folder/"controls.json").exists() and any(cache.iterdir()):
            raise ValueError("Unexpected cache contents")
        publish(folder, "controls.json", encode(spec))
    if (folder/"controls.json").read_bytes() != encode(spec):
        raise ValueError("Unverified single-run provenance")
    start = monotonic()
    if build:
        for i, case in enumerate(planned, 1):
            _, hit = run_one(binary, cache, case)
            print(f"{i}/{len(planned)} {monotonic()-start:.1f}s", case.key, "cache" if hit else "computed", flush=True)
    data = [gzip.decompress((cache/(case.key+".csv.gz")).read_bytes()) for case in planned]
    summaries = table([score(case, raw) for case, raw in zip(planned, data, strict=True)])
    if spec != design(binary, followup):
        raise ValueError("Changed inputs or executable during collection")
    if build:
        publish(folder, "controls.csv", summaries)
    if (folder/"controls.csv").read_bytes() != summaries:
        raise ValueError("Changed single-run results")
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=BUILD)
    parser.add_argument("--followup", action="store_true")
    parser.add_argument("--build", action="store_true")
    opts = parser.parse_args()
    traces = controls(opts.root, opts.followup, opts.build)
    print("Verified", len(traces), "historical individual cases", sha(b"".join(traces)))
