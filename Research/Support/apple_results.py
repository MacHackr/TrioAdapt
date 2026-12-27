"""Reject partial Apple host runs, including an empty -only-testing selector."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
from urllib.parse import unquote

TESTS = Path(__file__).resolve().parents[2] / "TrioTests"


def package_archive(text):
    """Only whole, optimized SwiftPM-only files are absent from the debug iOS test host."""
    lines = text.strip().splitlines()
    if not lines or lines[0].strip() != "#if SWIFT_PACKAGE && !DEBUG":
        return False
    directives = [line.strip() for line in lines if line.lstrip().startswith(("#if ", "#else", "#endif"))]
    if directives != ["#if SWIFT_PACKAGE && !DEBUG", "#endif"] or lines[-1].strip() != "#endif":
        raise ValueError("Mixed archive and native suite. Split the sources before selecting Apple tests.")
    return True


def native_source(text):
    """Keep the native test host's branches. Reject unfamiliar Swift conditions."""
    lines, stack = [], []
    active = True
    for line in text.splitlines():
        directive = line.strip()
        if not re.match(r"#(?:if|elseif|else|endif)\b", directive):
            if active:
                lines.append(line)
            continue
        if directive in ("#if SWIFT_PACKAGE", "#if !SWIFT_PACKAGE"):
            stack.append((active, False))
            active = active and directive == "#if !SWIFT_PACKAGE"
        elif directive == "#else" and stack and not stack[-1][1]:
            parent = stack[-1][0]
            stack[-1] = parent, True
            active = parent and not active
        elif directive == "#endif" and stack:
            active = stack.pop()[0]
        else:
            raise ValueError(f"Check conditional test selection for {directive}")
    if stack:
        raise ValueError("Missing #endif in test source")
    return "\n".join(lines)


def catalog_suites(text):
    """Include the original Swift catalog, linked framework artwork and static pump metadata."""
    suites = {}
    headers = list(re.finditer(r'(?m)^@Suite\("([^"]+)"\) struct (\w+Tests) \{', text))
    for index, header in enumerate(headers):
        end = headers[index + 1].start() if index + 1 < len(headers) else len(text)
        name, label = header[2], header[1]
        count = len(re.findall(r"@Test\b", text[header.end():end]))
        if name in suites or not count:
            raise ValueError(f"Missing or duplicated device test suite {name}")
        suites[name] = (label, count)
    if ({key: n for key, (_, n) in suites.items()} !=
            {"DeviceCatalogTests": 14, "DeviceIconTests": 5, "OnboardingPumpTests": 6}):
        raise ValueError("Check upstream device catalog selectors against the reference")
    return suites


def discover():
    suites = catalog_suites((TESTS/"DeviceCatalogTests.swift").read_text())
    for folder in ("TrioAdaptTests", "TrioAdaptAppTests"):
        for path in sorted((TESTS / folder).glob("*Tests.swift")):
            text = path.read_text()
            if package_archive(text):
                if folder != "TrioAdaptTests" or not path.stem.endswith("ArchiveTests"):
                    raise ValueError(f"Unexpected package-only suite {path.name}")
                continue
            text = native_source(text)
            if path.stem in suites or not re.fullmatch(r"[a-zA-Z0-9_]+Tests", path.stem):
                raise ValueError(f"Duplicate or invalid suite {path.stem}")
            label = re.search(r'@Suite\s*\(\s*"([^"]+)"', text)
            if not label or not re.search(r"\bstruct\s+" + path.stem + r"\b", text):
                raise ValueError(f"Check the test selector for {path.name}")
            count = len(re.findall(r"@Test\b", text))
            if not count:
                raise ValueError(f"No @Test in {path.name}")
            suites[path.stem] = (label[1], count)
    if not {"BenchLinkTests", "BenchInterlockTests", "BenchRenderingTests",
            "BenchDeviceStatusTests", "BenchIdentityTests"} <= suites.keys():
        raise ValueError("Incomplete bench test source set")
    return suites


def nodes(groups):
    for group in groups:
        yield group
        yield from nodes(group.get("children", []))


def verify(summary, tree, suites):
    if summary.get("failedTests") != 0 or summary.get("skippedTests", 0) != 0:
        raise ValueError("Failed, skipped or unknown test case")
    minimum = sum(n for _, n in suites.values())
    if summary.get("passedTests", 0) < minimum:
        raise ValueError(f"Expected at least {minimum} tests")
    found = set()
    for node in nodes(tree.get("testNodes", [])):
        if node.get("result", "").lower() not in ("passed", "success"):
            continue
        identifiers = " ".join(unquote(node.get(k, "")) for k in ("name", "nodeIdentifier", "nodeIdentifierURL"))
        for name, (label, _) in suites.items():
            if node.get("name") == label or re.search(r"\b" + name + r"\b", identifiers):
                found.add(name)
    if suites.keys() != found:
        raise ValueError("No passing evidence for: " + ", ".join(sorted(suites.keys() - found)))
    return len(found), summary["passedTests"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("work", type=Path, nargs="?")
    parser.add_argument("--selectors", action="store_true", help="List exactly the native suites required by verify")
    args = parser.parse_args()
    if args.selectors == bool(args.work):
        parser.error("Choose either --selectors or an xcresult export directory")
    if args.selectors:
        for name in discover():
            print(f"-only-testing:TrioTests/{name}")
        raise SystemExit(0)
    folder = args.work
    status = json.loads((folder / "summary.json").read_bytes())
    details = json.loads((folder / "tests.json").read_bytes())
    names, count = verify(status, details, discover())
    print(f"Apple test host reports {count} passing cases across all {names} required suites.")
