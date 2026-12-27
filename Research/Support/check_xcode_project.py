"""Check TrioAdapt's actual Xcode target membership, build steps and linked local products."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
BASELINE = "3491b2b12894cabc5701f9b036be00e25c685485"
PROJECT = "Trio.xcodeproj/project.pbxproj"
WORKSPACE = ROOT / "Trio.xcworkspace"
METADATA = "42e3600c7b34edc5d20f403593551e776eaa39072b84a8577dd1633176dfbeeb"
REMOVED = {"Swiftformat", "Run Script: Capture Release Notes", "Run Script: Copy dSYM to Crashlytics"}


def parse(path):
    # Both Apple plutil and swift-corelibs-foundation can read the OpenStep project format.
    raw = subprocess.check_output(["plutil", "-convert", "json", "-o", "-", "--", str(path)])
    return json.loads(raw)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def target(document, name):
    objects = document["objects"]
    items = [objects[key] for key in objects[document["rootObject"]]["targets"] if objects[key]["name"] == name]
    require(len(items) == 1 and items[0]["isa"] == "PBXNativeTarget", f"No unique native {name} target")
    return items[0]


def check_baseline(document):
    with TemporaryDirectory() as work:
        path = Path(work)/"original.pbxproj"
        path.write_bytes(subprocess.check_output(["git", "show", f"{BASELINE}:{PROJECT}"], cwd=ROOT))
        old = parse(path)
    objects = old["objects"]
    app = target(old, "Trio")
    removed = []
    for key in list(app["buildPhases"]):
        phase = objects[key]
        if phase["isa"] == "PBXShellScriptBuildPhase" and phase.get("name") in REMOVED:
            removed.append(phase["name"])
            app["buildPhases"].remove(key)
            del objects[key]
    require(len(removed) == len(REMOVED) and set(removed) == REMOVED, "Wrong baseline scripts")
    for key in objects[app["buildConfigurationList"]]["buildConfigurations"]:
        values = objects[key]["buildSettings"]
        icon = "ASSETCATALOG_COMPILER_INCLUDE_ALL_APPICON_ASSETS"
        require(values[icon] == "YES", "Unexpected reference icon selection")
        values[icon] = "NO"
    require(old == document, "Unreviewed change to the original Xcode project graph")


def check_targets(document):
    objects = document["objects"]
    app = target(document, "Trio")
    tests = target(document, "TrioTests")
    require(any(objects.get(objects[key].get("target")) == app for key in tests["dependencies"]),
            "Tests do not depend on the app")
    for item in (app, tests):
        name = item["name"]
        configs = [objects[key] for key in objects[item["buildConfigurationList"]]["buildConfigurations"]]
        require(sorted(c["name"] for c in configs) == ["Debug", "Release"], f"{name}: configurations")
        for config in configs:
            setting = config["buildSettings"]
            require(setting["IPHONEOS_DEPLOYMENT_TARGET"] == "17.6" and setting["SWIFT_VERSION"] == "5.0",
                    f"{name}: unexpected iOS or Swift version")
        folders = [objects[k] for k in item["fileSystemSynchronizedGroups"] if objects[k]["path"] == name]
        require(len(folders) == 1, f"{name}: synchronized source root absent")
        folder = folders[0]
        require(folder["isa"] == "PBXFileSystemSynchronizedRootGroup", f"{name}: wrong folder kind")
        for key in folder.get("exceptions", ()):
            require("TrioAdapt" not in json.dumps(objects[key]), f"{name}: unexpected membership exception")
        require(not any("TrioAdapt" in path for path in folder.get("explicitFolders", ())),
                f"{name}: resources would be nested inside a folder reference")
    phases = [(key, phase) for key, phase in objects.items() if phase["isa"] == "PBXShellScriptBuildPhase"]
    require(len(phases) == 1, "Only the local build details script is expected")
    key, phase = phases[0]
    require(key in app["buildPhases"] and phase["shellScript"].strip() == '"${SRCROOT}/scripts/capture-build-details.sh"',
            "Unexpected app build command")
    require(hashlib.sha256((ROOT/"scripts/capture-build-details.sh").read_bytes()).hexdigest() == METADATA,
            "Review the local metadata script before building")


def frameworks(document):
    objects = document["objects"]
    phases = [objects[k] for k in target(document, "Trio")["buildPhases"]]

    def names(kind):
        phase, = [p for p in phases if p["isa"] == kind and
                  (kind == "PBXFrameworksBuildPhase" or p.get("name") == "Embed Frameworks")]
        refs = [objects[objects[key]["fileRef"]] for key in phase["files"] if "fileRef" in objects[key]]
        return [r["path"] for r in refs if r.get("sourceTree") == "BUILT_PRODUCTS_DIR"]

    linked = names("PBXFrameworksBuildPhase")
    copied = names("PBXCopyFilesBuildPhase")
    require(len(linked) == len(set(linked)) == 30 and sorted(linked) == sorted(copied),
            "Different local framework sets linked and embedded")
    return set(linked)


def produces_for_ios(objects, root, target):
    """Match both configurations and inherit a project's platform when the target omits it."""
    def settings(entry):
        return {objects[key]["name"]: objects[key]["buildSettings"]
                for key in objects[entry["buildConfigurationList"]]["buildConfigurations"]}

    parent = settings(root)
    configs = settings(target)
    if not {"Debug", "Release"} <= configs.keys():
        return False
    for name in ("Debug", "Release"):
        values = {**parent.get(name, {}), **configs[name]}
        sdk = values.get("SDKROOT")
        platforms = values.get("SUPPORTED_PLATFORMS", "").split()
        if sdk and sdk != "iphoneos":
            return False
        if platforms and not {"iphoneos", "iphonesimulator"} <= set(platforms):
            return False
        if not sdk and not platforms:
            return False
    return True


def workspace_products():
    refs = ET.parse(WORKSPACE/"contents.xcworkspacedata").findall(".//FileRef")
    products = Counter()
    seen = set()
    for ref in refs:
        kind, relative = ref.attrib["location"].split(":", 1)
        path = ROOT/relative
        require(kind == "group" and path.is_dir() and path not in seen and path.resolve().is_relative_to(ROOT),
                f"{relative}: missing or repeated workspace member")
        seen.add(path)
        if path.suffix != ".xcodeproj":
            require((path/"Package.swift").is_file(), f"{relative}: package manifest missing")
            continue
        if path == ROOT/"Trio.xcodeproj":
            continue
        project = parse(path/"project.pbxproj")
        objects = project["objects"]
        for key in objects[project["rootObject"]]["targets"]:
            obj = objects[key]
            if (obj["isa"] == "PBXNativeTarget" and "productReference" in obj
                    and produces_for_ios(objects, objects[project["rootObject"]], obj)):
                products[objects[obj["productReference"]]["path"]] += 1
    require(len(seen) == 18 and ROOT/"Trio.xcodeproj" in seen, "Incomplete original workspace")
    return products


def verify(workspace=False, baseline=False):
    document = parse(ROOT/PROJECT)
    check_targets(document)
    linked = frameworks(document)
    if baseline:
        check_baseline(document)
        print("Original project graph preserved apart from two icon flags and three removed script phases.")
    if workspace:
        available = workspace_products()
        missing = sorted(f for f in linked if available[f] != 1)
        require(not missing, f"No unique local framework producer for {missing}")
        print("All 18 workspace members and 30 local framework producers present.")
    print("Trio and TrioTests source roots, deployment targets, local script and linked products checked. No iOS build.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", action="store_true", help="Requires checked-out submodules")
    parser.add_argument("--baseline", action="store_true", help="Requires the complete baseline commit")
    args = parser.parse_args()
    verify(workspace=args.workspace, baseline=args.baseline)
