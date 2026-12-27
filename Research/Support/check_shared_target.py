"""Type-check the portable shared sources with the app's conditional compilation.

No Apple UI or driver framework is simulated. The native integration is checked by apple.sh on macOS.
With --route, also compile and run the local signal test without a package build or package flags.
"""
import argparse
import platform
from pathlib import Path
import subprocess
import tempfile

from verify_sources import sources

ROOT = Path(__file__).resolve().parents[2]
SUPPORT = ROOT / "Research/Support"


def command(*args):
    subprocess.run([str(x) for x in args], cwd=ROOT, check=True)


def compile_module(directory, *, emit_objects, optimized=False, root=ROOT):
    objects = []

    def build(name):
        if not emit_objects:
            return []
        objects.append(directory / f"{name}.o")
        return ["-emit-object", "-o", objects[-1]]

    shared = sources(root / "AlgorithmPackage")
    logger_path = shared.pop("APS/OpenAPSSwift/AlgorithmLoggingShim.swift")
    logger = logger_path.read_text()
    if logger.count("#if TRIO_ALGORITHM_PACKAGE") != 1 or logger.count("#endif") != 1:
        raise ValueError("Check upstream logging shim before continuing")
    # Activate just this package's stand-in for the app logger in a temporary file.
    # No target source or compiler setting in the repository is edited.
    shim = directory / "Logger.swift"
    shim.write_text(logger.replace("#if TRIO_ALGORITHM_PACKAGE", "").replace("#endif", ""))
    args = ["swiftc", "-swift-version", "5", "-I", directory, "-parse-as-library", "-whole-module-optimization"]
    if optimized:
        args.append("-O")
    if platform.system() == "Linux":
        for name in ("CoreGraphics", "LinuxLocalization"):
            command("swiftc", "-parse-as-library", "-emit-module", *build(name), "-module-name", name,
                    "-emit-module-path", directory / f"{name}.swiftmodule", root / "Research/Support" / f"{name}.swift")
        args += ["-Xfrontend", "-import-module", "-Xfrontend", "LinuxLocalization"]
    elif platform.system() == "Darwin":
        arch = platform.machine()
        args += ["-target", f"{arch}-apple-macosx14.0"]
    else:
        raise ValueError("This check supports only Linux and macOS")
    command(*args, "-emit-module", *build("Trio"), "-enable-testing", "-module-name", "Trio",
            "-emit-module-path", directory / "Trio.swiftmodule", shim, *shared.values())
    return args, objects, len(shared)


def check(directory, route=False):
    args, objects, count = compile_module(directory, emit_objects=route)
    tests = sorted((ROOT / "TrioTests/TrioAdaptTests").rglob("*.swift"))
    if route:
        from check_bench_pipeline import fixture
        path = directory / "Route.swift"
        path.write_text(fixture())
        command(*args, path, *objects, "-o", directory / "route")
        command(directory / "route")
    command(*args, "-typecheck", "-module-name", "TrioAdaptTests", *tests)
    print(f"Type-checked {count} shared files and {len(tests)} portable test files without the package-only flag.")
    print("Logging shim in use. This check is not an iOS SDK build.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--route", action="store_true")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="TrioAdapt-shared-") as target:
        check(Path(target), route=args.route)
