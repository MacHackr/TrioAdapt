"""TA-28. Compile an isolated diagnostic on the frozen portable module. Never edit an app source."""
from __future__ import annotations

import argparse
import gzip
from hashlib import sha256
from pathlib import Path
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

from metrics import Case, LENGTH, START, DAY, parse

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
TEMPLATE = HERE / "ReturnProbe.swift.in"
SOURCE = "Trio/Sources/APS/TrioAdapt/"
FROZEN = "350f580a22412e235d803f17d90c2e5af0a737bc"
CONTROL = "ffb10e2d6f9468509466f860b50b717e44ab72099bf8254db3cf013c7214157e"
WRITER = "97d1592f0006d822103b43230176caafff0796e8791995c56d2d7554ed5602f8"
CACHE = ROOT/"Research/.build/return-state"
END = START+DAY
EVENTS = ("pulseUp", "pulseDown", "stable")
MATRICES = {"primary": (range(3, 11), range(4101, 4105)), "transfer": (range(101, 109), (8101, 8102))}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(data):
    return sha256(data).hexdigest()


def cases(plan):
    subjects, seeds = MATRICES[plan]
    return [Case("adapt", s, z, event, "fixed") for s in subjects for z in seeds for event in EVENTS]


def pinned(name, expected):
    data = sp.check_output(["git", "show", FROZEN+":"+SOURCE+name+".swift"], cwd=ROOT)
    require(sha(data) == expected, "Pinned Swift source differs")
    return data.decode()


def once(text, key, new):
    require(key and text.count(key) == 1, "Missing or ambiguous source location")
    return text.replace(key, new)


def derive(controller, writer):
    require(sha(controller.encode()) == CONTROL and sha(writer.encode()) == WRITER, "Unexpected input")
    field = "        private var estimator: NeedEstimator"
    method = "            let profile = input.profile"
    decision = "            let factor = inferred?.factor ??"
    text = once(controller, "struct PredictiveController:", "struct ReturnDiagnostic:")
    text = once(text, field, field+"""
        var restore = false
        private var saved: NeedEstimator?
        private var probeStep = 0""")
    text = once(text, method, """            defer { probeStep += 1 }
"""+method)
    text = once(text, decision, """            if probeStep == warmup { saved = estimator }
            if restore && probeStep == warmup + day {
                guard let saved else { throw Metabolism.Failure.invalidInput }
                estimator = saved
            }
"""+decision)
    close = "\n    }\n#endif"
    export = writer[writer.index("        private static func export("):writer.rindex(close)]
    main = once(TEMPLATE.read_text(), "    // INSERT_ARCHIVED_WRITER", export)
    return "@testable import Trio\n"+text+"\n"+main


def compile_program(directory):
    sys.path.insert(0, str(ROOT/"Research/Support"))
    from build_phone_module import DEFAULT, SHARED, load
    require(SHARED == FROZEN, "Wrong app module")
    build, flags, objects = load(DEFAULT)
    source = directory/"Diagnostic.swift"
    source.write_text(derive(pinned("Control/PredictiveController", CONTROL), pinned("StudyExport", WRITER)))
    binary = directory/"return-probe"
    sp.run([*flags, source, *objects, "-o", binary], cwd=ROOT, check=True)
    print("diagnostic", sha(source.read_bytes()), build["files"]["Trio.o"], flush=True)
    return binary


def split_pair(payload, expected):
    lines = payload.splitlines(keepends=True)
    require(len(lines) == 2*(LENGTH+1) and lines[0] == lines[LENGTH+1], "Expected two complete series")
    original, changed = lines[:LENGTH+1], lines[LENGTH+1:]
    require(sha(b"".join(original)) == expected, "Control differs from TA-01/03")
    require(original[:END+1] == changed[:END+1], "Different prior history")
    a, b = [parse(b"".join(points)) for points in (original, changed)]
    # At the fork only the decision, receipt and within-interval nadir may change.
    for field in ("step", "cgm", "plasma", "peripheral", "hepatic", "absorption", "grams", "reported",
                  "noise", "review", "scale", "rescue"):
        require(a[END][field] == b[END][field], f"{field}: different predecision state")
    for field in ("factor", "uncertainty"):
        require(b[END][field] == a[START][field], f"{field}: saved estimate was not restored")
    require(all(x["cgm"] is not None and x["scale"] == 1 and x["review"] == "none" for x in a+b),
            "Require complete fixed-profile timing")
    for x, y in zip(a, b):
        require(all(x[k] == y[k] for k in ("peripheral", "hepatic", "absorption", "grams", "reported", "noise")),
                "Different external input")
    return a, b, sha(b"".join(changed)), sha(b"".join(original[:END+1]))


def generate(plan, program, limit=None):
    from exposure import read, source, RESULTS
    original = read(RESULTS, source(plan), {})
    CACHE.mkdir(parents=True, exist_ok=True)
    for i, case in enumerate(cases(plan)[:limit], 1):
        output = sp.check_output([program, str(case.subject), str(case.seed), case.scenario], timeout=120)
        split_pair(output, original[case]["sha256"])
        path = CACHE/(case.key+".csv.gz")
        if path.exists():
            require(gzip.decompress(path.read_bytes()) == output, "Non-reproducible output")
        else:
            with TemporaryDirectory(dir=CACHE) as folder:
                staging = Path(folder)/path.name
                staging.write_bytes(gzip.compress(output, compresslevel=1, mtime=0))
                staging.rename(path)
        if i == 1 or i % 8 == 0:
            print(plan, i, case.key, "verified", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", choices=(*MATRICES, "all"))
    parser.add_argument("--probe", action="store_true", help="Only the first case of each named family")
    args = parser.parse_args()
    with TemporaryDirectory() as work:
        binary = compile_program(Path(work))
        for plan in MATRICES if args.plan == "all" else (args.plan,):
            generate(plan, binary, 1 if args.probe else None)
