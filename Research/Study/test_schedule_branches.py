from dataclasses import asdict, replace
from unittest import TestCase

from metrics import Case
from necessity import Branch, MASKS
from prefix import sha
from schedule_branches import check, details, rank, select, verify
from schedule_cases import PLANS, arms, direct_cases, fixed


def histories(bits):
    return [Branch(m, bits, m, (0,)*25) for m in MASKS if m & bits == m]


def sample(bits=5):
    group = histories(bits)
    case = Case("regime", 7, 4102, "down", "fixed")
    sources = [sha(f"trace {m}".encode()) for m in MASKS]
    rows = [dict(**asdict(case), offered=r.offered, sha256=sources[r.offered]) for r in group]
    link = dict(**asdict(case), classes=len(group), evidence_sha256="b"*64)
    item = details("primary", case, group, rows, link)
    row = {**item, "sources": sources, "direct_sha256": "c"*64, "exact_bytes": 1000}
    return case, item, row


class StrongestBranchTests(TestCase):
    def test_28_disjoint_cases_and_896_direct_histories(self):
        chosen = []
        previous = set(direct_cases())
        for plan in PLANS:
            jobs = fixed(plan, arms(plan))
            # Deliberately make all the old controls the top-ranked if not explicitly excluded.
            groups = {c: histories(21 if (plan, c) in previous else 1) for c in jobs}
            marked = {arm: max((c for c in jobs if c.arm == arm and (plan, c) not in previous),
                               key=lambda c: (c.subject, c.seed, c.scenario)) for arm in arms(plan)}
            for c in marked.values():
                groups[c] = histories(5)
            cells = select(plan, groups)
            self.assertEqual(cells, list(marked.values()))
            self.assertFalse(any((plan, c) in previous for c in cells))
            self.assertEqual(cells, select(plan, dict(reversed(groups.items()))))
            chosen.extend(cells)
            self.assertRaises(ValueError, select, plan, {c: x for c, x in groups.items() if c.arm != arms(plan)[0]})
        self.assertEqual(len(set(chosen)), 28)
        self.assertEqual(len(chosen)*len(MASKS), 896)

    def test_identical_class_counts_tie_by_edits_then_id_seed_and_scenario(self):
        case, _, _ = sample()
        first = histories(5)
        self.assertLess(rank(case, first), rank(case, [first[0], first[1], first[2], first[0]]))
        for later in (replace(case, subject=8), replace(case, seed=4103), replace(case, scenario="up")):
            self.assertLess(rank(case, first), rank(later, first))
        very_bad = (1728, 1728, 1728, 1728, 1728, 1728, 100, *((288, 288, 288)*6))
        altered = [replace(b, loss=very_bad) for b in first]
        self.assertEqual(rank(case, first), rank(case, altered))

    def test_reverse_mapping_links_and_singleton_rejection(self):
        case, detail, row = sample()
        self.assertEqual(detail["leaders"], [0, 1, 4, 5])
        self.assertEqual(detail["assigned"], [m & 5 for m in MASKS])
        self.assertEqual(detail["changes"], [m & 5 for m in MASKS])
        self.assertEqual(verify([row], [(case, detail)], {})["branching"], 1)
        for key, changed in (("sources", row["sources"][:31]), ("sources", ["f"*64]*32),
                             ("sources", [*row["sources"][:31], "not a digest"]),
                             ("direct_sha256", "bad"), ("assigned", [0]*32), ("extra", True),
                             ("exact_bytes", -1), ("exact_bytes", True), ("classes", 1), ("changes", [0]*32)):
            self.assertRaises(ValueError, check, {**row, key: changed}, detail)
        single, single_info, single_row = sample(0)
        self.assertRaises(ValueError, verify, [single_row], [(single, single_info)], {})
        self.assertRaises(ValueError, verify, [], [(case, detail)], {})
        self.assertRaises(ValueError, verify, [row, row], [(case, detail)], {})
        report = verify([row, single_row], [(case, detail), (single, single_info)], {})
        self.assertEqual((report["single"], report["branching"], report["histories"]), (1, 1, 64))
