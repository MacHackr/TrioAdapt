"""Reject partial Apple host runs, including an empty -only-testing selector."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
from urllib.parse import unquote

TESTS = Path(__file__).resolve().parents[2] / "TrioTests"


def discover():
    suites = {}
    for folder in ("TrioAdaptTests", "TrioAdaptAppTests"):
        for path in sorted((TESTS / folder).glob("*Tests.swift")):
            text = path.read_text()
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
    parser.add_argument("work", type=Path)
    folder = parser.parse_args().work
    status = json.loads((folder / "summary.json").read_bytes())
    details = json.loads((folder / "tests.json").read_bytes())
    names, count = verify(status, details, discover())
    print(f"Apple test host reports {count} passing cases across all {names} required suites.")
