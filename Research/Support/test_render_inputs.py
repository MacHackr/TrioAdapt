"""The non-Apple runner checks the actual view inputs and stops before rendering."""
import re
import unittest

from check_render_inputs import ROOT, SIZES, TESTS, extract, fixture, member


class RenderInputTests(unittest.TestCase):
    def test_native_test_inventory_and_caption(self):
        emitted = fixture()
        self.assertEqual(len(re.findall(r"^    @Test\b", emitted, re.M)), sum(SIZES.values()))
        self.assertEqual(emitted.count("@Suite(.serialized)"), len(SIZES))
        self.assertIn("func matched() async throws", emitted)
        self.assertIn("trial.validatedPack(Group.bundled(trial))", emitted)
        self.assertIn("let pair = try TrioAdapt.BandComparison(trial)", emitted)
        self.assertEqual(emitted.count("@Test(arguments: [320, 393, 430])"), 6)
        clock = (ROOT/"Trio/Sources/Modules/TrioAdapt/TrioAdaptTiming.swift").read_text()
        self.assertIn(member(clock, "    static func caption(_ window: Window)"), emitted)
        for token in ("import UIKit", "import SwiftUI", "ImageRenderer", "AdaptCard", "ColorScheme",
                      "AdaptBandReport", ".uiImage"):
            self.assertNotIn(token, emitted)

    def test_explicit_recheck_if_a_parameter_changes(self):
        bench = (TESTS/"BenchRenderingTests.swift").read_text()
        with self.assertRaisesRegex(ValueError, "Recheck widths"):
            extract("Bench", bench.replace("arguments: [320, 393, 430]", "arguments: [310]"))
        with self.assertRaisesRegex(ValueError, "Unrecognized test inputs"):
            extract("Bench", bench.replace("width: Int", "scale: Double"))

    def test_incomplete_or_apple_dependent_setup_is_refused(self):
        band = (TESTS/"BandRenderingTests.swift").read_text()
        with self.assertRaisesRegex(ValueError, "update the list"):
            extract("Band", band + band)
        with self.assertRaisesRegex(ValueError, "Missing view boundary"):
            extract("Band", band.split("            for width")[0])
        with self.assertRaisesRegex(ValueError, "Apple-only type"):
            extract("Band", band.replace("let first =", "let apple = ImageRenderer()\n            let first ="))
        with self.assertRaisesRegex(ValueError, "Unexpected preparation"):
            extract("Band", band.replace("            for width in", "             for width in"))
