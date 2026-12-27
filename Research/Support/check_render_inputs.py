"""Run model preparation before the first SwiftUI view of each native rendering test.

Linux Swift 6.2 + an up-to-date module from Research/swift.sh test. This test has no Apple views.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import platform
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

from check_identity import comparison_files
from check_sensor_pipeline import flags, member, ROOT

TESTS = ROOT/"TrioTests/TrioAdaptAppTests"
BENCH = ROOT/"Trio/Sources/APS/TrioAdapt/Bench"
PRELUDE = """import Foundation
import Testing
@testable import Trio
@main private enum Verify {
    static func main() async {
        await Testing.__swiftPMEntryPoint() as Never
    }
}
"""

# Stop before SwiftUI types appear. Keep the actual setup and model checks, including async methods.
END = re.compile(r"(?m)^( +)(?:for (?:width in |style in \[ColorScheme|item in windows)|let (?:view|cards) = )")
SIZES = dict(Band=1, Bench=18, Low=2, Pool=1)
# Mark values normally consumed by the first rendered view as used.
UNUSED = {"paired": "pair, first", "signalExamples": "result", "layout": "trace",
          "reducedCadence": "two, five", "intervention": "name, trace, other", "timing": "label",
          "offset": "note", "model": "index", "details": "runs"}


def extract(family, original):
    methods = original.split("\n    @Test(")[1:]
    if len(methods) != SIZES[family]:
        raise ValueError(f"{family}: update the list of rendering test inputs")
    generated = [f"@MainActor @Suite(.serialized) struct {family}RenderInputs {{"]
    for fragment in methods:
        block = fragment.split("\n    }\n", 1)[0]
        signature = re.search(r"\bfunc ([a-zA-Z0-9_]+)\(([^)]*)\)([^{]*)\{", block)
        if not signature:
            raise ValueError(f"{family}: no method declaration")
        name, arguments, _ = signature.groups()
        if arguments and arguments != "width: Int":
            raise ValueError(f"Unrecognized test inputs for {name}")
        if arguments and "arguments:[320,393,430]" not in "".join(block[:signature.start()].split()):
            raise ValueError(f"Recheck widths for {name}")
        header = "    @Test" + ("(arguments: [320, 393, 430])" if arguments else "") + " "
        body = block[signature.start():]
        stop = END.search(body)
        if stop:
            indent = len(stop[1])
            if indent not in (8, 12):
                raise ValueError(f"Unexpected preparation statement in {name}")
            body = body[:stop.start()].rstrip()
            if name in UNUSED:
                body += "\n" + " "*indent + "_ = (" + UNUSED[name] + ")"
            if indent == 12:
                body += "\n        }"
        elif name != "scenarios":
            raise ValueError(f"Missing view boundary in {name}")
        if re.search(r"\b(?:SwiftUI|UIKit|Adapt[A-Z]\w+|ImageRenderer|ColorScheme)\b",
                     body.replace("AdaptWindowDetail.caption", "")):
            raise ValueError(f"{name}: Apple-only type before the input boundary")
        generated.append(header + body + "\n    }")
    return "\n".join([*generated, "}"])


def fixture():
    files = sorted(TESTS.glob("*RenderingTests.swift"))
    names = [p.name.removesuffix("RenderingTests.swift") for p in files]
    if names != sorted(SIZES):
        raise ValueError("Recheck inputs after changing the Apple rendering suites")
    clock = (ROOT/"Trio/Sources/Modules/TrioAdapt/TrioAdaptTiming.swift").read_text()
    caption = member(clock, "    static func caption(_ window: Window)")
    label = "private enum AdaptWindowDetail {\n    typealias Window = TrioAdapt.BenchLink.Window\n" + caption + "}"
    return "\n".join([PRELUDE, label, *(extract(k, p.read_text()) for k, p in zip(names, files, strict=True))])


def run(configuration):
    if platform.system() != "Linux":
        raise RuntimeError("Run the actual Apple presentation tests on an Apple host")
    build = ROOT/"AlgorithmPackage/.build"/configuration
    objects = sorted((build/"Trio.build").glob("*.swift.o"))
    imports, libraries = flags()
    for source in BENCH.glob("*.swift"):
        obj = build/"Trio.build"/(source.name+".o")
        if obj not in objects or obj.stat().st_mtime_ns < source.stat().st_mtime_ns:
            raise ValueError(f"Rebuild {configuration} after changing {source.name}")
    with TemporaryDirectory(prefix="TrioAdapt-models-") as work:
        folder = Path(work)
        for key, path in comparison_files().items():
            shutil.copyfile(path, folder/key)
        program = folder/"Inputs.swift"
        binary = folder/"Check"
        program.write_text(fixture())
        subprocess.run(["swiftc", "-swift-version", "5", "-parse-as-library", "-I", build/"Modules",
                        *imports, program, *objects, *libraries, "-o", binary], check=True)
        result = subprocess.run([binary], text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        print(result.stdout, end="")
        result.check_returncode()
        if f"Test run with {sum(SIZES.values())} tests in {len(SIZES)} suites passed" not in result.stdout:
            raise ValueError("Check the Swift Testing summary: not all model inputs were accounted for")
    print(f"Checked {sum(SIZES.values())} native rendering-test inputs. No SwiftUI or iOS build.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-c", "--configuration", choices=["debug", "release"], default="debug")
    run(parser.parse_args().configuration)
