from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from check_view_bindings import (CONTROL, DASHBOARD, START, VIEWS, negative_control, projected,
                                 signatures, sources)


class ViewBindingTests(TestCase):
    def test_only_dependencies_are_replaced(self):
        files = sources()
        self.assertEqual(len(files), 27)
        for name, result in files.items():
            original = (VIEWS / name).read_text().splitlines()
            copied = result.removeprefix(START).splitlines()
            self.assertEqual(copied, ["" if s.startswith("import ") else s for s in original])

    def test_temporary_control_is_local_to_two_properties(self):
        before = sources()[DASHBOARD]
        broken = negative_control(before)
        self.assertEqual(sum(a != b for a, b in zip(before.splitlines(), broken.splitlines(), strict=True)), 2)
        for original, wrong in CONTROL:
            self.assertIn(wrong, broken)
            self.assertIn(original, before)
            self.assertNotIn(wrong, before)
        with self.assertRaises(ValueError):
            negative_control(broken)

    def test_no_silently_discarded_inputs(self):
        for error in ("import UIKit", "    import SwiftUI", "import SwiftUI\n#if DEBUG", "import ExtraModule",
                      "@testable import Trio", "import SwiftUI\nimport SwiftUI"):
            with self.assertRaises(ValueError):
                projected(error+"\nstruct Example {}")
        with TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                sources(Path(tmp))

    def test_signatures_cannot_shadow_the_compiled_models_or_views(self):
        base = signatures()
        with TemporaryDirectory() as tmp:
            altered = Path(tmp)/"shim"
            for extra in ("struct TrioAdapt {}", "struct AdaptSummaryView {}", "@main struct App {}"):
                altered.write_text(base+"\n"+extra+"\n")
                with self.assertRaises(ValueError):
                    signatures(altered)
