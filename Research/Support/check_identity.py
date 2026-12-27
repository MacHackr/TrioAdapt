"""Verify the target, localized identity and resources. No SDK substitute or code-signing claim."""
import argparse
from pathlib import Path
import json
import plistlib
import re
import struct
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
RESOURCES = ROOT / "Trio/Resources"
NAMES = ("CFBundleName", "CFBundleDisplayName")
ICON = "trioAdapt"
PACK = re.compile(r"TA[0-9]{2}-[0-9]+-[0-9]+(?:-zones)?\.json")


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


def check_localizations(data):
    names = data["strings"]
    locales = set(names[NAMES[0]]["localizations"])
    require({"de", "en"} <= locales and len(locales) >= 22, "Missing app name localizations")
    for key in NAMES:
        values = names[key]["localizations"]
        require(set(values) == locales, f"{key} has different locales")
        for code, unit in values.items():
            require(unit["stringUnit"]["value"] == "TrioAdapt", f"{code} overrides {key}")
    return len(locales)


def verify_icons():
    icon = RESOURCES / ("Icons/" + ICON + ".icon")
    config = json.loads((icon / "icon.json").read_bytes())
    layer = config["groups"][0]["layers"][0]
    require(layer["image-name"] == ICON + ".png", "Unexpected primary icon asset")
    payload = (icon / "Assets" / layer["image-name"]).read_bytes()
    require(payload[:8] == b"\x89PNG\r\n\x1a\n" and payload[12:16] == b"IHDR", "Expected PNG icon")
    require(struct.unpack(">IIBB", payload[16:26]) == (1024, 1024, 8, 2), "Expected an opaque RGB icon at 1024 px")
    catalog = RESOURCES / "Assets.xcassets/app_icon_images"
    require(json.loads((catalog / "Contents.json").read_bytes())["properties"]["provides-namespace"], "No namespace")
    asset = catalog / (ICON + ".imageset")
    name = json.loads((asset / "Contents.json").read_bytes())["images"][0]["filename"]
    require(name == ICON + ".svg" and ET.parse(asset / name).getroot().get("viewBox") == "0 0 1024 1024",
            "Missing settings icon")


def scheme_check():
    workspace = ET.parse(ROOT / "Trio.xcworkspace/contents.xcworkspacedata")
    refs = {tag.get("location") for tag in workspace.findall(".//FileRef")}
    require("group:Trio.xcodeproj" in refs, "App not in original workspace")
    project = ROOT / "Trio.xcodeproj"
    text = (project / "project.pbxproj").read_text()
    for name in ("Trio", "Trio Tests"):
        scheme = ET.parse(project / f"xcshareddata/xcschemes/{name}.xcscheme")
        app = scheme.find(".//BuildableReference[@BuildableName='Trio.app']")
        require(app is not None and app.get("BlueprintName") == "Trio", f"No Trio app in {name}")
        require(app.get("BlueprintIdentifier") + " /* Trio */ = {" in text, "Different app target")
        if name == "Trio Tests":
            test = scheme.find(".//TestableReference[@skipped='NO']/BuildableReference[@BuildableName='TrioTests.xctest']")
            require(test is not None and test.get("BlueprintIdentifier") + " /* TrioTests */ = {" in text,
                    "No TrioTests test host")
    for entry in ['ASSETCATALOG_COMPILER_APPICON_NAME = "$(APP_ICON)";',
                  "ASSETCATALOG_COMPILER_INCLUDE_ALL_APPICON_ASSETS = NO;",
                  'TEST_HOST = "$(BUILT_PRODUCTS_DIR)/Trio.app/Trio";',
                  "INFOPLIST_FILE = Trio/Resources/Info.plist;",
                  "CODE_SIGN_ENTITLEMENTS = Trio/Resources/Trio.entitlements;"]:
        require(text.count(entry) == 2, f"Unexpected Debug/Release configuration for {entry}")
    groups = text.split("/* Begin PBXFileSystemSynchronizedRootGroup section */")[1].split("/* End PBXFileSystem")[0]
    require("path = Trio;" in groups and "path = TrioTests;" in groups, "Expected synchronized roots missing")
    exclusions = text.split("/* Begin PBXFileSystemSynchronizedBuildFileExceptionSet section */")[1]
    require("TrioAdapt" not in exclusions.split("/* End PBXFileSystem")[0], "Bench path excluded from synchronized groups")
    require("TRIO_ALGORITHM_PACKAGE" not in text, "Development CLI must not enter app target")


def check_sources():
    scheme_check()
    verify_icons()
    info = plistlib.loads((RESOURCES / "Info.plist").read_bytes())
    entitlements = plistlib.loads((RESOURCES / "Trio.entitlements").read_bytes())
    require(all(info[k] == "$(APP_DISPLAY_NAME)" for k in (*NAMES, "CBBundleDisplayName")), "Inconsistent name")
    require(info["AppGroupID"] == "$(APP_GROUP_ID)", "Wrong app group metadata")
    require("aps-environment" not in entitlements, "Remote notification entitlement found")
    require(not any(k.startswith("com.apple.developer.healthkit") for k in entitlements),
            "Health store entitlement found")
    require("remote-notification" not in info["UIBackgroundModes"], "Remote background notification enabled")
    require("bluetooth-central" in info["UIBackgroundModes"], "Bluetooth support missing")
    require(entitlements["com.apple.security.application-groups"] == ["$(APP_GROUP_ID)"], "Shared group override")
    require([u["CFBundleURLSchemes"] for u in info["CFBundleURLTypes"]] == [["$(APP_URL_SCHEME)"]],
            "Unexpected URL registration")
    config = (ROOT / "Config.xcconfig").read_text().split("#include?")[-1]
    require("APP_ICON = " + ICON in config.splitlines(), "Wrong AppIcon after overrides")
    locales = check_localizations(json.loads((RESOURCES / "InfoPlist.xcstrings").read_bytes()))
    print(f"Source checks passed for Trio, TrioTests, icon, schemes, app group and {locales} localized names.")


def comparison_files(root=RESOURCES, *, complete=None):
    """Keep the original sensor packs and retrospective display supplements distinct."""
    signals = {p.name: p for p in (root/"TrioAdapt").glob("*.json")}
    bands = {p.name: p for p in (root/"TrioAdaptPlasma").glob("*.json")}
    require(signals and bands, "Missing synthetic sensor or model archive")
    require(all(PACK.fullmatch(n) and not n.endswith("-zones.json") for n in signals),
            "Malformed sensor pack name")
    require(all(n.endswith("-zones.json") and n.removesuffix("-zones.json")+".json" in signals for n in bands),
            "Unmatched model supplement")
    if complete is None:
        complete = (ROOT / "Research/Results/ReferenceIndex.json").is_file()
    if complete:
        require(len(signals) == len(bands) == 96, "Incomplete final set of comparison resources")
    return {**signals, **bands}


def check_product(app):
    info = plistlib.loads((app / "Info.plist").read_bytes())
    require(info["CFBundleIdentifier"] == "org.nightscout.offline.trioadapt.bench", "Unexpected offline bundle")
    require("remote-notification" not in info.get("UIBackgroundModes", ()), "Unexpected remote background mode")
    require(info["AppGroupID"] == "group.org.nightscout.offline.trioadapt.bench", "Unexpected offline group")
    require(info["CFBundleExecutable"] == "Trio" and (app / "Trio").is_file(), "Missing Trio executable")
    require(all(info[k] == "TrioAdapt" for k in NAMES), "Wrong installed name")
    require([u["CFBundleURLSchemes"] for u in info["CFBundleURLTypes"]] == [["TrioAdaptBench"]], "Wrong URL scheme")
    icons = info["CFBundleIcons"]
    require(icons["CFBundlePrimaryIcon"]["CFBundleIconName"] == ICON, "Wrong primary icon")
    require(not icons.get("CFBundleAlternateIcons"), "Unexpected alternate icon")
    files = comparison_files()
    bundled = {p.name for p in app.iterdir() if PACK.fullmatch(p.name)}
    require(bundled == set(files), "Missing or unexpected synthetic comparison files in the built app")
    for name, resource in files.items():
        actual = app / name
        require(not actual.is_symlink() and actual.is_file() and actual.read_bytes() == resource.read_bytes(),
                f"Changed resource {name}")
    print(f"Built product check passed with {len(files)} synthetic data files.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--product", type=Path, help="Built offline Trio.app from apple.sh only")
    args = parser.parse_args()
    check_sources()
    print(f"Checked {len(comparison_files())} source sensor and model files.")
    if args.product:
        check_product(args.product)
