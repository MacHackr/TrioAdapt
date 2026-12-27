"""Exercise the actual Xcode graph and mutations that would silently detach bench code."""
from copy import deepcopy
import shutil
import unittest

from check_xcode_project import PROJECT, ROOT, check_targets, frameworks, parse, produces_for_ios, target


class IOSProductTests(unittest.TestCase):
    def test_platform_and_configuration_matching(self):
        items = dict(cd=dict(buildConfigurations=["pd", "pr"]), ct=dict(buildConfigurations=["td", "tr"]))
        root = dict(buildConfigurationList="cd")
        app = dict(buildConfigurationList="ct")
        for label, name in (("d", "Debug"), ("r", "Release")):
            items["p"+label] = dict(name=name, buildSettings=dict(SDKROOT="iphoneos"))
            items["t"+label] = dict(name=name, buildSettings={})
        self.assertTrue(produces_for_ios(items, root, app))
        items["td"]["buildSettings"]["SDKROOT"] = "watchos"
        self.assertFalse(produces_for_ios(items, root, app))
        items["td"]["buildSettings"] = dict(SUPPORTED_PLATFORMS="iphonesimulator iphoneos")
        self.assertTrue(produces_for_ios(items, root, app))
        items["tr"]["buildSettings"]["SUPPORTED_PLATFORMS"] = "iphonesimulator"
        self.assertFalse(produces_for_ios(items, root, app))
        items["ct"]["buildConfigurations"].pop()
        self.assertFalse(produces_for_ios(items, root, app))


@unittest.skipUnless(shutil.which("plutil"), "Requires Apple or swift-corelibs plutil")
class XcodeGraphTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.project = parse(ROOT/PROJECT)

    def test_root_targets(self):
        check_targets(self.project)
        names = frameworks(self.project)
        self.assertEqual(len(names), 30)
        self.assertTrue({"LoopKit.framework", "G7SensorKit.framework", "OmnipodKit.framework",
                         "MinimedKit.framework", "TandemKit.framework"} <= names)

    def test_script_injection_and_unbound_tests(self):
        mutated = deepcopy(self.project)
        mutated["objects"]["extra"] = dict(isa="PBXShellScriptBuildPhase", shellScript="echo added")
        self.assertRaisesRegex(ValueError, "Only the local", check_targets, mutated)
        mutated = deepcopy(self.project)
        target(mutated, "TrioTests")["dependencies"] = []
        self.assertRaisesRegex(ValueError, "depend on the app", check_targets, mutated)

    def test_missing_group_and_unembedded_product(self):
        mutated = deepcopy(self.project)
        target(mutated, "Trio")["fileSystemSynchronizedGroups"] = []
        self.assertRaisesRegex(ValueError, "synchronized", check_targets, mutated)
        mutated = deepcopy(self.project)
        files = [p for p in mutated["objects"].values() if p.get("name") == "Embed Frameworks"
                 and p.get("isa") == "PBXCopyFilesBuildPhase" and len(p["files"]) > 25]
        self.assertEqual(len(files), 1)
        files[0]["files"].clear()
        self.assertRaisesRegex(ValueError, "embedded", frameworks, mutated)
