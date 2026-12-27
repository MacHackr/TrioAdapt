"""Synthetic data only. No signing material, devices or personal identifiers."""
from contextlib import redirect_stdout
import io
from pathlib import Path
import plistlib
import tempfile
import unittest
from unittest.mock import patch, call

import check_signed as signed

TEAM = "AAA1112223"
PREFIX = "BBB3334445"
BUNDLE = "org.nightscout." + TEAM + ".trioadapt.bench"
IDENTITY = TEAM, BUNDLE, PREFIX


def product(role):
    info = {"CFBundleIdentifier": BUNDLE + role,
            "DTPlatformName": "watchos" if role.startswith(signed.WATCH) else "iphoneos"}
    grant = {signed.TEAM: TEAM, signed.ID: PREFIX + "." + BUNDLE + role, "get-task-allow": True}
    if role != signed.LIVE:
        info["AppGroupID"] = "group." + BUNDLE
        grant[signed.GROUPS] = [info["AppGroupID"]]
    if role in (signed.LIVE, signed.COMPLICATION):
        info["NSExtension"] = {"NSExtensionPointIdentifier": "com.apple.widgetkit-extension"}
    if role == signed.WATCH:
        info["WKCompanionAppBundleIdentifier"] = BUNDLE
    if role == "":
        grant.update({signed.NFC: ["TAG"], signed.SENSITIVE: True})
        info["UIBackgroundModes"] = ["bluetooth-central"]
    return info, grant


def layout(app):
    watch = app / "Watch" / "Bench watch.app"
    folders = {"": app, signed.LIVE: app / "PlugIns" / "One.appex", signed.WATCH: watch,
               signed.COMPLICATION: watch / "PlugIns" / "Two.appex"}
    for role, folder in folders.items():
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "Info.plist").write_bytes(plistlib.dumps(product(role)[0]))
        (folder / "embedded.mobileprovision").write_bytes(b"fixture")
    return folders


class SignedTests(unittest.TestCase):
    def test_application_prefix_may_differ_from_team(self):
        _, main = product("")
        self.assertEqual(signed.app_identity(main), IDENTITY)
        for key, invalid in ((signed.TEAM, "offline"), (signed.TEAM, "AAA111222X"), (signed.ID, BUNDLE),
                             (signed.ID, PREFIX + "." + BUNDLE + ".live"), (signed.ID, "*")):
            with self.assertRaises(signed.VerificationError):
                signed.app_identity({**main, key: invalid})

    def test_entitlements_per_target(self):
        for role in signed.ROLES:
            info, grant = product(role)
            signed.check_role(role, info, grant, IDENTITY)
            for key, bad in ((signed.GROUPS, ["group." + BUNDLE, "other"]), (signed.TEAM, PREFIX),
                             ("get-task-allow", False), ("get-task-allow", 1), (signed.ID, "other"),
                             ("com.apple.developer.healthkit", True), ("aps-environment", "development"),
                             ("keychain-access-groups", ["*"]), ("com.apple.developer.siri", True),
                             (signed.NFC, ["OTHER"]), (signed.SENSITIVE, False)):
                with self.subTest(role=role, key=key), self.assertRaises(signed.VerificationError):
                    signed.check_role(role, info, {**grant, key: bad}, IDENTITY)
            for key in grant:
                with self.assertRaises(signed.VerificationError):
                    signed.check_role(role, info, {k: v for k, v in grant.items() if k != key}, IDENTITY)

    def test_metadata_including_nested_targets(self):
        for role in signed.ROLES:
            info, grant = product(role)
            for key in info:
                with self.subTest(role=role, key=key), self.assertRaises(signed.VerificationError):
                    signed.check_role(role, {k: v for k, v in info.items() if k != key}, grant, IDENTITY)
            for key, value in (("AppGroupID", "other"), ("UIBackgroundModes", ["remote-notification", "bluetooth-central"]),
                               ("CFBundleIdentifier", BUNDLE + ".wrong"), ("DTPlatformName", "iphonesimulator")):
                with self.assertRaises(signed.VerificationError):
                    signed.check_role(role, {**info, key: value}, grant, IDENTITY)

    def test_incomplete_or_extra_product(self):
        with tempfile.TemporaryDirectory() as work:
            app = Path(work).resolve()/"Trio.app"
            folders = layout(app)
            self.assertEqual(signed.paths(app), folders)
            extra = app/"PlugIns"/"Another.xctest"
            extra.mkdir()
            with self.assertRaises(signed.VerificationError):
                signed.paths(app)
            extra.rmdir()
            meta = folders[signed.COMPLICATION]/"embedded.mobileprovision"
            meta.unlink()
            with self.assertRaises(signed.VerificationError):
                signed.paths(app)
            meta.symlink_to(app/"embedded.mobileprovision")
            with self.assertRaises(signed.VerificationError):
                signed.paths(app)

    def test_read_only_flow(self):
        with tempfile.TemporaryDirectory() as work, patch.object(signed.sys, "platform", "darwin"), \
             patch.object(signed, "read_tool") as read_tool, patch.object(signed, "check_sources"), \
             patch.object(signed, "check_product") as product_check, redirect_stdout(io.StringIO()) as output:
            app = Path(work).resolve()/"Trio.app"
            folders = layout(app)

            def tool(binary, *args):
                if args[0] == "--display":
                    role = next(role for role, folder in folders.items() if folder == args[-1])
                    return plistlib.dumps(product(role)[1])
                return b""

            read_tool.side_effect = tool
            signed.check_signed(app)
            self.assertEqual(output.getvalue(), "")
            product_check.assert_called_once_with(app, BUNDLE)
            self.assertEqual(read_tool.call_count, 10)
            verify = "/usr/bin/codesign"
            for folder in folders.values():
                self.assertIn(call(verify, "--verify", "--strict", folder), read_tool.call_args_list)
                self.assertIn(call(verify, "--display", "--entitlements", "-", "--xml", folder),
                              read_tool.call_args_list)
            self.assertIn(call(verify, "--verify", "--deep", "--strict", app), read_tool.call_args_list)
            self.assertIn(call("/usr/bin/xcrun", "lipo", app/"Trio", "-verify_arch", "arm64"),
                          read_tool.call_args_list)

    def test_failed_apple_tool_does_not_log_values(self):
        with patch.object(signed.subprocess, "run") as process:
            process.return_value.returncode = 1
            process.return_value.stdout = b"fixture not to print"
            with self.assertRaises(signed.VerificationError) as failure:
                signed.read_tool("test", "--verify", "private-path")
            self.assertNotIn("fixture", str(failure.exception))
            self.assertNotIn("private-path", str(failure.exception))
            self.assertEqual(process.call_args.kwargs["stderr"], signed.subprocess.DEVNULL)


if __name__ == "__main__":
    unittest.main()
