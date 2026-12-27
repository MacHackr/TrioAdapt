"""Type-check how the 27 native view files use the portable Trio module.

Linux only. No UI runtime, SDK compatibility test or driver implementation.
Use apple.sh with Xcode for the real app and the rendering tests.
"""
from __future__ import annotations

import argparse
from pathlib import Path
import platform
import re
import subprocess
from tempfile import TemporaryDirectory

from check_shared_target import ROOT, SUPPORT, compile_module

VIEWS = ROOT / "Trio/Sources/Modules/TrioAdapt"
SIGNATURES = SUPPORT / "ViewHarness/Signatures.swift.in"
IMPORTS = {"SwiftUI", "Charts", "LoopKit", "LoopKitUI", "MockKit", "Swinject"}
DASHBOARD = "TrioAdaptDashboard.swift"
START = "import Foundation\n@testable import Trio\n"
CONTROL = (
    ("private var selection: TrioAdapt.Replay { setup.trial }",
     "private var selection: TrioAdapt.Replay { setup.missingTestField }"),
    ("private var comparator: TrioAdapt.Arm { setup.comparator }",
     "private var comparator: TrioAdapt.Arm { setup.trial }"),
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def projected(text):
    """Replace imports only. Refuse silently skipped views and conditional code."""
    imports = []
    lines = []
    for line in text.splitlines(keepends=True):
        if line.startswith("import "):
            name = line.strip()[7:]
            require(name in IMPORTS, "Unknown dependency in view file: "+name)
            imports.append(name)
            lines.append("\n")
        else:
            require(not re.search(r"^\s*(?:#if|@testable|import\b)", line), "Check conditional code or new import")
            lines.append(line)
    require(imports.count("SwiftUI") == 1, "One SwiftUI import required for each view file")
    return START+"".join(lines)


def sources(folder=VIEWS):
    files = sorted(folder.rglob("*.swift"))
    require(len(files) == 27 and all(p.parent == folder and not p.is_symlink() for p in files),
            "Check the native view files after the inventory changed")
    result = {p.name: projected(p.read_text()) for p in files}
    require(DASHBOARD in result, "The dashboard must be in the set")
    return result


def signatures(path=SIGNATURES):
    text = path.read_text()
    require(text.startswith(START) and "@main" not in text, "Signatures are only for a type check")
    require([line for line in text.splitlines() if "TrioAdapt" in line] == [
        "extension TrioAdapt.BenchReadiness {"], "Do not replace a real model in the UI signatures")
    require(not re.search(r"(?m)^\s*(?:enum|typealias|class|struct|protocol|extension)\s+Adapt", text),
            "Do not replace a view in the UI signatures")
    return text


def negative_control(original):
    """Two deliberately broken reads in a temporary copy. Neither edit touches the repository."""
    for before, after in CONTROL:
        require(original.count(before) == 1, "Update the dashboard negative control")
        original = original.replace(before, after)
    return original


def check(directory, module, *, controls):
    available = sources()
    src = directory / "views"
    src.mkdir()
    (src / "Signatures.swift").write_text(signatures())
    for name, copy in available.items():
        (src / name).write_text(copy)
    cmd = ["swiftc", "-swift-version", "5", "-I", module, "-whole-module-optimization", "-typecheck",
           "-parse-as-library", "-module-name", "ViewBindings", *sorted(src.glob("*.swift"))]
    subprocess.run(cmd, check=True)
    print(f"Checked model use in {len(available)} native files. Presentation signatures only.", flush=True)
    if controls:
        (src / DASHBOARD).write_text(negative_control(available[DASHBOARD]))
        broken = subprocess.run(cmd, capture_output=True, text=True)
        errors = [line for line in broken.stderr.splitlines() if DASHBOARD in line and "error:" in line]
        require(broken.returncode != 0 and any("missingTestField" in line for line in errors)
                and any("Replay" in line and "Arm" in line for line in errors),
                "Missing one of the two expected diagnostics:\n"+broken.stderr[:2000])
        print("Rejected a nonexistent field and the wrong type in a separate dashboard copy.")
    print("No iOS SDK, layout, device, or runtime validation.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--controls", action="store_true", help="Also check two deliberate model access errors")
    args = parser.parse_args()
    require(platform.system() == "Linux", "On macOS use the native apple.sh check")
    with TemporaryDirectory(prefix="TrioAdapt-views-") as temp:
        dest = Path(temp)
        compile_module(dest, emit_objects=False)
        check(dest, dest, controls=args.controls)
