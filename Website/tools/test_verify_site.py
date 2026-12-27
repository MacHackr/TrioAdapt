from pathlib import Path
import unittest

from verify_site import FAMILIES, KNOWN, inventory, plan


class SiteCoverage(unittest.TestCase):
    def test_partial_is_distinct_from_complete(self):
        tables = {"curve":(("primary",), ("primary","validation"))}
        self.assertEqual(inventory(tables, False), {"curve":["validation"]})
        with self.assertRaises(ValueError):
            inventory(tables, True)
        self.assertEqual(inventory({"table":(("a","b"),("b","a"))}, True), {})

    def test_each_group_identified_once(self):
        for names in ((), ("a","a"), ("a","unexpected")):
            with self.assertRaises(ValueError):
                inventory({"items":(names,("a","b"))},False)

    def test_every_projection_loaded_once(self):
        files = [Path(name+".js") for name in [*KNOWN,*FAMILIES]]
        scripts = ["data/"+p.name for p in files]
        self.assertEqual(plan(files, scripts)[0], tuple(FAMILIES))
        for bad in (scripts[1:], scripts+scripts[:1], scripts+["data/fake.js"]):
            with self.assertRaises(ValueError):
                plan(files, bad)
        with self.assertRaises(ValueError):
            plan([*files,Path("bad.js")],[*scripts,"data/bad.js"])

    def test_curve_omission_is_reported(self):
        files = [Path(name+".js") for name in (*KNOWN,"primary")]
        scripts = ["data/"+p.name for p in files]
        groups, gaps = plan(files, scripts)
        self.assertEqual(groups, ("primary",))
        self.assertEqual(set(gaps["curves"]), set(FAMILIES)-{"primary"})
        with self.assertRaises(ValueError):
            plan(files, scripts, True)


if __name__ == "__main__":
    unittest.main()
