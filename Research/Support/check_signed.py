"""Read local development signatures for the isolated TrioAdapt bench. No installation or profile export."""
from __future__ import annotations

import argparse
from pathlib import Path
import plistlib
import re
import subprocess
import sys

from check_identity import check_product, check_sources

TEAM = "com.apple.developer.team-identifier"
GROUPS = "com.apple.security.application-groups"
NFC = "com.apple.developer.nfc.readersession.formats"
SENSITIVE = "com.apple.developer.usernotifications.time-sensitive"
ID = "application-identifier"
COMMON = {ID, TEAM, "get-task-allow", "keychain-access-groups"}
WATCH = ".watchkitapp"
LIVE = ".LiveActivity"
COMPLICATION = WATCH + ".TrioWatchComplication"
ROLES = {"", WATCH, LIVE, COMPLICATION}


class VerificationError(ValueError):
    """Only fixed messages may be sent to the console."""


def require(condition, detail):
    if not condition:
        raise VerificationError(detail)


def app_identity(signed):
    team = signed.get(TEAM, "")
    require(isinstance(team, str) and re.fullmatch(r"[A-Z0-9]{10}", team), "Missing development team")
    bundle = "org.nightscout." + team + ".trioadapt.bench"
    app_id = signed.get(ID, "")
    require(isinstance(app_id, str) and re.fullmatch(r"[A-Z0-9]{10}\." + re.escape(bundle), app_id),
            "Wrong signed iPhone identifier")
    # Older developer accounts can have a distinct App ID prefix.
    return team, bundle, app_id.split(".", 1)[0]


def check_role(role, info, signed, identity):
    team, bundle, prefix = identity
    require(role in ROLES, "Unexpected application or extension")
    require(info.get("CFBundleIdentifier") == bundle + role, "Bundle identifier mismatch")
    require(signed.get(TEAM) == team and signed.get(ID) == prefix + "." + bundle + role,
            "Signed application or team mismatch")
    require(signed.get("get-task-allow") is True, "Expected a development signature")
    require(signed.get("keychain-access-groups", [signed[ID]]) == [signed[ID]],
            "Check shared keychain access")
    allowed = COMMON.copy()
    if role != LIVE:
        allowed.add(GROUPS)
        require(signed.get(GROUPS) == ["group." + bundle] and info.get("AppGroupID") == "group." + bundle,
                "Unexpected or missing app group")
    else:
        require("AppGroupID" not in info, "Unexpected Live Activity group")
    if role == "":
        allowed.update((NFC, SENSITIVE))
        require(signed.get(NFC) == ["TAG"] and signed.get(SENSITIVE) is True,
                "Check the NFC and local notification capabilities")
        require("bluetooth-central" in info.get("UIBackgroundModes", []), "Missing local Bluetooth mode")
    require(set(signed) <= allowed, "Unreviewed entitlement, Health access or remote notifications")
    require("remote-notification" not in info.get("UIBackgroundModes", []), "Remote background mode")
    platform = "watchos" if role in (WATCH, COMPLICATION) else "iphoneos"
    require(info.get("DTPlatformName") == platform, "Expected an iPhone or Watch device product")
    if role == WATCH:
        require(info.get("WKCompanionAppBundleIdentifier") == bundle, "Watch companion mismatch")
    if role in (LIVE, COMPLICATION):
        require(info.get("NSExtension", {}).get("NSExtensionPointIdentifier") == "com.apple.widgetkit-extension",
                "Unexpected extension kind")


def paths(app):
    """Match the four executable products in the original workspace, independent of display names."""
    watch = list((app / "Watch").glob("*.app"))
    live = list((app / "PlugIns").glob("*.appex"))
    require(len(watch) == len(live) == 1, "Missing or unexpected Watch app or iPhone extension")
    complication = list((watch[0] / "PlugIns").glob("*.appex"))
    require(len(complication) == 1, "Missing or unexpected Watch extension")
    roles = {"": app, WATCH: watch[0], LIVE: live[0], COMPLICATION: complication[0]}
    found = {app} | {p for p in app.rglob("*") if p.suffix.lower() in {".app", ".appex", ".xctest"}}
    require(found == set(roles.values()), "Unexpected nested product")
    for folder in roles.values():
        require(folder.is_dir() and not folder.is_symlink() and folder.resolve().is_relative_to(app),
                "Product is linked outside the bundle")
        for name in ("Info.plist", "embedded.mobileprovision"):
            require((folder/name).is_file() and not (folder/name).is_symlink(), "Missing local product metadata")
    return roles


def read_tool(tool, *args):
    """Do not echo identifiers, paths, command traces, certificates or entitlements."""
    try:
        job = subprocess.run([tool, *args], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             stdin=subprocess.DEVNULL, timeout=120, check=False)
    except (OSError, subprocess.SubprocessError):
        raise VerificationError("Apple verification tool unavailable or timed out") from None
    require(job.returncode == 0, "Local signature or architecture check failed")
    return job.stdout


def check_signed(app):
    require(sys.platform == "darwin", "Requires macOS with Apple developer tools")
    require(app.suffix == ".app" and app.is_dir() and not app.is_symlink(), "Expected a local application")
    app = app.resolve()
    roles = paths(app)
    check_sources()
    read_tool("/usr/bin/codesign", "--verify", "--deep", "--strict", app)
    read_tool("/usr/bin/xcrun", "lipo", app / "Trio", "-verify_arch", "arm64")
    identity = None
    for role, product in roles.items():
        read_tool("/usr/bin/codesign", "--verify", "--strict", product)
        signed = plistlib.loads(read_tool("/usr/bin/codesign", "--display", "--entitlements", "-", "--xml", product))
        info = plistlib.loads((product / "Info.plist").read_bytes())
        if role == "":
            identity = app_identity(signed)
        check_role(role, info, signed, identity)
    check_product(app, identity[1])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("app", type=Path, help="Local development-signed Trio.app")
    args = parser.parse_args()
    try:
        check_signed(args.app)
    except VerificationError as exc:
        sys.exit(str(exc))
    except Exception:
        # A plist parser can include raw values in its errors.
        sys.exit("Unable to read or verify a local signature or product")
    print("Development product passed local checks for four signed bundles. No device or profile check.")
