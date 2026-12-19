"""Study 119. Run with python3 -m unittest discover -s tools."""
from math import pi
from unittest import TestCase

from goblets import expansion, followers, matching, neighbours, seals, volume


class GobletsTests(TestCase):
    def test_cone_cut_halfway_and_expanded(self):
        cone = [(0, 10), (10, 0)]
        self.assertAlmostEqual(volume(cone, 1), pi / 3)
        self.assertAlmostEqual(volume(cone, 1, gap=5), pi / 24)
        self.assertAlmostEqual(volume(cone, 2), 8 * pi / 3)
        self.assertEqual(volume(cone, 1, gap=11), 0)
        self.assertAlmostEqual(volume(cone, 1, wall_shift=10), 4 * pi / 3)

    def test_orientation_and_repetition(self):
        seq = {("a", "b", "a", "b")}
        self.assertEqual(neighbours(seq, -1)["a"]["b"], 1)
        self.assertEqual(neighbours(seq, 1)["b"]["a"], 1)
        self.assertEqual(list(matching(("a", "b", "c"), ("a", "b"))), [((), ("c",))])

    def test_site_medium_grade_and_variant_sensitivity(self):
        records = [
            (("460", "510"), 1, "Harappa", "SEAL", "Good"),
            (("460", "510"), 2, "x", "TAB", "Good"),
            (("463", "510"), 3, "y", "SEAL", "Poor"),
            (("460", "503"), 4, "x", "SEAL", "Fine"),
            (("460", "503"), 5, "x", "SEAL", "Fine"),
        ]
        tests = {(r[0], r[1]): r[-2] for r in seals(records)
                 if r[3:7] == ("510", "before", "503", "before")}
        self.assertEqual(tests[("any", "separate")], 0)
        self.assertEqual(tests[("any", "merged")], 1)
        self.assertEqual(tests[("Fair+", "merged")], 0)
        self.assertIn(("any", "before box", "463", "503", 0), list(followers(records)))

    def test_context_and_companion_are_distinct(self):
        seqs = [(1, "697"), (1, "123"), (2, "700 033"), (2, "123"),
                (3, "390 697 151"), (4, "700 033 151")]
        records = [(tuple(q.split()), k, "x", "TAB", "Fine") for k, q in seqs]
        def check():
            return next(r for r in expansion(records) if r[:3] == ("697", "tablets", "700 033"))
        row = check()
        self.assertEqual(row[6:9], (0, 1, 0))
        self.assertEqual(row[11], 1)
        records.append((("390", "700", "033", "151"), 5, "x", "TAB", "Fine"))
        self.assertEqual(check()[8], 1)
