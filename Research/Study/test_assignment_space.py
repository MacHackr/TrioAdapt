from __future__ import annotations

from itertools import product
import unittest

import numpy as np

from assignment_space import COUNTS, EXTREMES, MODES, census, choose, classify, rank, withhold


def blank(n=2, seeds=2, arms=3):
    return np.zeros((n,seeds,arms,45),dtype=np.int64)


def simple(grid):
    """Small oracle with Python integers and complete explicit choices, no split or vectorized condition."""
    n,starts,m,fields = grid.shape
    rows = [dict(k=k,**dict.fromkeys(COUNTS,0),**dict.fromkeys(EXTREMES,None)) for k in range(n+1)]
    for choices in product(range(m), repeat=n):
        row = rows[sum(x != 0 for x in choices)]
        per = [[sum(int(grid[i,z,arm,j]) for z in range(starts)) for j in range(fields)]
               for i,arm in enumerate(choices)]
        total = [sum(x) for x in zip(*per,strict=True)]
        ok = sum(v <= 0 for v in total[:12])
        d1,d2 = total[28:30]
        saving = d1 < 0 and d2 < 0
        row["draws"] += 1
        row["sensor"] += int(ok == 12)
        row["fewer"] += int(saving)
        if saving:
            row["best_times_if_fewer"] = max(row["best_times_if_fewer"] or 0,ok)
        if ok != 12 or not saving:
            continue
        row["main"] += 1
        row["best_min_saving_if_main"] = max(row["best_min_saving_if_main"] or 0,min(-d1,-d2))
        each = all(all(v <= 0 for v in p[:12]) for p in per)
        model = all(v <= 0 for v in total[12:28])
        extra = (d1-total[30] < 0 and d2-total[30] < 0)
        back = all(v <= 0 for v in total[31:])
        row["main_each_profile"] += int(each)
        row["main_model"] += int(model)
        row["main_stable"] += int(extra)
        row["main_return"] += int(back)
        row["main_all"] += int(each and model and extra and back)
    return rows


class AssignmentSpaceTests(unittest.TestCase):
    def test_strict_changes_not_ties(self):
        panel = blank(1,2,2)
        self.assertEqual(census(panel),simple(panel))
        panel[0,0,1,28] = -1
        self.assertEqual(census(panel)[1]["main"],0)
        panel[0,0,1,29] = -1
        self.assertEqual(census(panel)[1]["main_all"],1)
        panel[0,0,1,30] = -1
        self.assertEqual(census(panel)[1]["main_stable"],0)
        self.assertEqual(census(panel),simple(panel))

    def test_cancellation_between_profiles(self):
        panel = blank(2,2,2)
        panel[:,0,1,28:30] = -1
        panel[:,0,1,0] = [2,-2]
        row = census(panel)[2]
        self.assertEqual((row["main"],row["main_each_profile"],row["main_all"]),(1,0,0))
        self.assertEqual(census(panel),simple(panel))
        self.assertFalse(classify(panel[:,0,1,:])["each_profile"])

    def test_model_and_return_can_independently_block(self):
        for slot,flag in [(12,"main_model"), (27,"main_model"),(31,"main_return"),(44,"main_return")]:
            panel = blank(2,2,2)
            panel[:,0,1,28:30] = -1
            panel[0,0,1,slot] = 1
            self.assertEqual(census(panel)[2][flag],0)
            self.assertEqual(census(panel)[2]["main"],1)
            self.assertEqual(census(panel),simple(panel))

    def test_small_grids_exact(self):
        rng = np.random.default_rng(26)
        for n,seeds,m in ((1,2,3),(2,3,7),(3,4,4),(4,2,4),(5,2,3),(6,2,2)):
            for center in (-2,-1,0):
                panel = rng.integers(-2+center,3+center,size=(n,seeds,m,45))
                panel[:,:,0,:] = 0
                expected = simple(panel)
                for block in (1,5,64):
                    self.assertEqual(census(panel,block),expected)

    def test_large_valid_totals_do_not_wrap(self):
        panel = blank(8,4,2)
        panel[:,:,1,28:30] = -1
        panel[:,:,1,3] = 1728
        self.assertEqual(census(panel)[8]["main"],0)
        self.assertEqual(census(panel)[8]["best_times_if_fewer"],11)

    def test_invalid_input(self):
        panel = blank()
        for value in (panel.astype(float), panel[:,:,:,:-1], panel+1, blank(9),blank(2,2,9)):
            self.assertRaises(ValueError,census,value)
        self.assertRaises(ValueError,census,panel,0)
        self.assertRaises(ValueError,withhold,panel,2,"profile")
        self.assertRaises(ValueError,withhold,blank(2,1),0,"profile")
        self.assertRaises(ValueError,choose,panel.sum(axis=1),"unknown")

    def test_no_access_to_held_out_start(self):
        rng = np.random.default_rng(20261227)
        panel = rng.integers(-5,5,(8,4,8,45))
        panel[:,:,0,:] = 0
        for mode,held in product(MODES,range(4)):
            selected,values = withhold(panel,held,mode)
            self.assertEqual(len(selected),8)
            for i,arm in enumerate(selected):
                self.assertEqual(values[i].tolist(),panel[i,held,arm,:].tolist())
            if mode.startswith("uniform"):
                self.assertEqual(len(set(selected)),1)
            if not mode.endswith("trio"):
                self.assertNotIn(0,selected)
            changed = panel.copy()
            changed[:,held,1:,:] = 1728
            self.assertEqual(withhold(changed,held,mode)[0],selected)

    def test_fixed_tie_breaks(self):
        panel = blank()
        self.assertEqual(withhold(panel,0,"uniform")[0],(1,1))
        self.assertEqual(withhold(panel,0,"uniform_or_trio")[0],(0,0))
        panel[0,1,2,28] = -1
        panel[1,1,1,29] = -1
        self.assertEqual(withhold(panel,0,"profile_or_trio")[0],(2,1))
        self.assertEqual(withhold(panel,0,"uniform_or_trio")[0],(1,1))
        panel[1,1,1,27] = 1
        self.assertEqual(withhold(panel,0,"uniform_or_trio")[0],(2,2))

    def test_observer_uses_only_declared_dimensions(self):
        a,b = np.zeros(45,dtype=np.int64), np.zeros(45,dtype=np.int64)
        b[12:24],b[30:] = -300,-100
        self.assertEqual(rank(a,1),rank(b,1))
        a[[0,1,7,28,29]] = [-3,2,3,-2,-1]
        self.assertEqual(rank(a,1),(2,3,5,-1,-3,0,-3,1))


if __name__ == "__main__":
    unittest.main()
