import unittest
from pathlib import Path

from figures import contexts, exclude, index, tables


class FigureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = {k: [dict(zip(names.split(), row, strict=True)) for row in rows]
                  for k, (names, rows) in tables(Path(__file__).resolve().parents[1] / "data")}

    def test_boundaries_and_order(self):
        s = ("617", "122", "003")
        self.assertEqual(list(contexts(s, 1, "line")), [("617", "_", "003")])
        self.assertEqual(list(contexts(s, 0, "neighbors")), [("^", "_", "122")])
        self.assertEqual(list(contexts(s, 1, "flank")), [])
        self.assertTrue(exclude(s, 1))
        self.assertTrue(exclude(("116", "032"), 0))
        self.assertFalse(exclude(("741", "125"), 1))

    def test_copies_have_one_vote(self):
        a = index([(("617", "122", "003"), k) for k in (1, 2)] + [(("110",), 3)], "line")
        self.assertEqual(a["122"], {("617", "_", "003"): {1, 2}})
        self.assertNotIn("110", a)

    def test_all_assignments(self):
        score = {(r["figures"], r["selection"]): (r["observed"], r["at_least"], r["assignments"])
                 for r in self.db["scores"] if r["view"] == "line" and r["metric"] == "contexts"}
        self.assertEqual(score["exact", "all"], (2, 4, 24))
        self.assertEqual(score["grouped", "all"], (3, 2, 24))
        self.assertEqual(score["grouped", "filtered"], (0, 24, 24))
        self.assertEqual(score["exact", "fair+"], (1, 6, 24))

    def test_find_and_variants(self):
        rod = [r for r in self.db["objects"] if r["excavation"] == "DK5081"]
        self.assertEqual({(r["key"], r["number"]) for r in rod}, {(2301, "434"), (4045, "434")})
        self.assertIn("122", rod[0]["fields"])
        self.assertIn("095-550", rod[1]["fields"])
        self.assertEqual({r["cells_110"] for r in self.db["objects"]
                          if r["cisi"] in ("M-161", "M-401")}, {"10/10", "6/6"})

    def test_ending_and_opposite(self):
        subset = [r for r in self.db["endings"] if r["preceding"] == "003 002"]
        self.assertEqual([(r["designs"], r["total"]) for r in subset if r["end"] == "861"],
                         [(4, 8), (2, 6)])
        self.assertTrue(all({"2301", "4045"}.isdisjoint(r["keys"].split()) for r in subset))
        group = self.db["opposites"][2]
        self.assertEqual(group["keys"], "1021 1740")
        self.assertEqual(group["twos"], 2)
