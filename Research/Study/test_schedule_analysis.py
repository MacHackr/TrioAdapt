from dataclasses import replace
from unittest import TestCase

from metrics import Case
from necessity import Branch, loss_vector
from schedule_analysis import calculate, verify_cell
from schedule_cases import arms, fixed
from schedule_check import COUNTS
from test_schedule_bounds import control


class ScheduleArchiveTests(TestCase):
    def setUp(self):
        self.c = Case("combined", 3, 4101, "down", "fixed")
        self.base = dict(control(3), sha256="d"*64)
        self.loss = loss_vector(self.base)
        self.summary = {replace(self.c, policy=p): self.base for p in ("fixed", "standard", "spaced")}
        markers = {k: "d"*64 for k in ("fixed", "standard", "spaced", "evidence_sha256")}
        self.links = dict(**vars(self.c), classes=1, **markers)
        self.row = dict(**vars(self.c), potential="sssss", offered=0, possible=0, executed=0,
                        plans=32, sha256="d"*64, stimuli="same", **dict(zip(COUNTS, self.loss, strict=True)))

    def test_links_and_coverage(self):
        result = verify_cell("primary", self.c, [self.row], self.links, self.summary)
        self.assertEqual(result, [Branch(0, 0, 0, self.loss)])
        for k, v in (("plans", 16), ("outside", 4), ("potential", "dddss"), ("stimuli", "other"),
                     ("sha256", "9"*64), ("offered", 5), ("low", 1), ("subject", 8)):
            bad = {**self.row, k: v}
            self.assertRaises(ValueError, verify_cell, "primary", self.c, [bad], self.links, self.summary)
        for k in ("classes", "spaced", "standard", "fixed"):
            link = {**self.links, k: "2"}
            self.assertRaises(ValueError, verify_cell, "primary", self.c, [self.row], link, self.summary)

    def test_all_conditions_count_four_profiles(self):
        source, controls, classes = {}, {}, {}
        for c in fixed("offset", (*arms("offset"), "trio")):
            dest = controls if c.arm == "trio" else source
            dest[c] = dest[replace(c, policy="standard")] = self.base
            if c.arm != "trio":
                classes[c] = [Branch(0, 0, 0, self.loss)]
        cases, groups = calculate("offset", source, controls, classes, False)
        self.assertEqual(len(cases), 1560)
        self.assertEqual(len(groups), 585)
        self.assertTrue(all(r["profiles"] == 4 and r["fixed_percent"] == 100 for r in groups))
        self.assertEqual({r["histories"] for r in groups if r["plan"] == "offset"}, {8})
        self.assertEqual({r["histories"] for r in groups if r["plan"] != "offset"}, {4})
        classes.pop(next(iter(classes)))
        self.assertRaises(ValueError, calculate, "offset", source, controls, classes, False)
