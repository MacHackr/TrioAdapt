from copy import deepcopy
from dataclasses import replace
from fractions import Fraction
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from inference import Pair
from metrics import DAY
from paired_analysis import gather
from paired_contrasts import comparisons, contrasts, losses, match, prepare
from paired_tables import one
from test_paired_evidence import sample_group


class PairedContrasts(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.c, _, cls.group = sample_group()
        cls.base = prepare(cls.group)

    def test_sensitivity_and_all_endpoints_keep_missing_returns(self):
        row = self.base.metrics["pulseUp"]
        self.assertEqual(row["distance","cgm_10","restricted_h"], 0)
        self.assertEqual(row["distance","cgm_5","censored"], 0)
        self.assertEqual(row["factor","twin_response","restricted_h"], 24)
        self.assertEqual(row["factor","twin_response","censored"], 1)
        self.assertEqual(row["factor","twin_return","restricted_h"], 6)
        self.assertEqual(row["fixed","first_post","cgm_tir"], 100)
        self.assertEqual(row["daily","first_post_vs_fixed","cgm_tir"], 0)
        self.assertFalse(any(k[0] == "daily" for k in self.base.metrics["down"]))

    def test_earlier_with_worse_outcome(self):
        a = deepcopy(self.group)
        b = deepcopy(self.group)
        for tag in ("cgm", "plasma"):
            first = one(b,"distances", scenario="pulseDown", level=tag, limit=10)
            first.update(restricted=DAY, absolute=8)
        row = one(a, "blocks", scenario="pulseDown", begin=DAY)
        row["cgm_inside"] -= 1
        row["cgm_below70"] += 1
        pairs = match({(3,405):prepare(a)}, {(3,405):prepare(b)}, "pulseDown")
        sensor, plasma = list(losses(pairs, "pulseDown"))
        self.assertEqual(sensor["earlier_worse"], 1)
        self.assertEqual(sensor["smaller_worse"], 1)
        self.assertEqual(sensor["more_tbr70"], 1)
        self.assertEqual(sensor["window"], "post")
        self.assertEqual(plasma["earlier_worse"], 0)
        self.assertEqual(plasma["earlier"], 1)

    def test_clusters_and_differences(self):
        k = ("fixed","full","cgm_tbr70")
        pairs = [Pair(3,1,{k:Fraction(1,2)},{k:1}), Pair(3,2,{k:Fraction(3,2)},{k:1}),
                 Pair(4,1,{k:1},{k:1}), Pair(4,2,{k:1},{k:1})]
        result, = contrasts(pairs)
        self.assertEqual((result["lo"], result["difference"], result["hi"]), (0,0,0))
        self.assertEqual((result["lower"],result["equal"],result["higher"]), (1,2,1))
        self.assertEqual(result["profiles_equal"], 2)
        self.assertRaises(ValueError, list, contrasts(pairs[:-1]))

    def test_different_histories_never_form_pairs(self):
        x = self.base
        for y in (replace(x, invariant="8"*64), replace(x, stimuli=())):
            self.assertRaises(ValueError,match,{(3,1):x},{(3,1):y},"down")
        self.assertRaises(ValueError,match,{(3,1):x},{(3,2):x},"down")
        self.assertRaises(ValueError,match,{},{},"down")

    def test_dynamic_and_reference_stages(self):
        self.assertRaises(ValueError, comparisons,"transfer","dynamic")
        self.assertEqual(comparisons("primary","dynamic"), [("adapt","logarithmic"),("adapt","sigmoid")])
        self.assertEqual(len(comparisons("primary","trio")), 6)
        self.assertEqual(len(comparisons("coordination","trio")), 4)
        self.assertNotIn(("adapt","ablation"), comparisons("coordination","controllers"))
        def fake(plan, step, source):
            return {replace(self.c, arm="adapt" if step == "controllers" else "trio"):self.group}, step
        with patch("paired_analysis.evidence", side_effect=fake):
            full, part, proofs = gather("primary","trio",Path("."))
            self.assertEqual(len(full), 2)
            self.assertEqual(len(part), 1)
            self.assertEqual(set(proofs), {"controllers","trio"})
            self.assertRaises(ValueError,gather,"primary","dynamic",Path("."))
