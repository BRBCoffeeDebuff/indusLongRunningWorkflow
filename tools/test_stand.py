import unittest
from itertools import product

from stand import animals, compare, completions, inserts, layouts, separate, supported, total


class PlacementTest(unittest.TestCase):
    def test_all_slots_and_no_implicit_reversal(self):
        q = ("240", "220")
        self.assertEqual(len(inserts(q, "520")), 3)
        self.assertEqual(supported(q, "520", ("240", "520", "220")), (True, True, True))
        self.assertEqual(supported(q, "520", ("520", "220", "240")), (False, False, True))
        self.assertEqual(supported(q, "520", ("220", "001", "520")), (False, False, False))
        self.assertEqual(supported(q, "520", ("520", "240", "220", "032")), (False, True, True))

    def test_duplicate_insertions_and_pair_filter(self):
        self.assertEqual(len(inserts(("390", "390"), "390")), 1)
        for q in product("ab", repeat=2):
            for v in product("abc", repeat=4):
                whole, block, _ = supported(q, "a", v)
                expected = any(w[:j] + w[j+1:] == q and w[j] == "a"
                               for w in (v[:3], v[1:]) for j in range(3))
                self.assertEqual((whole, block), (False, expected))

    def test_cross_site_and_deletion_check_agree(self):
        q = {7: (("003", "003"), "A", "390")}
        fields = {7: [{"cisi": "-"}]}
        rows = [(("390", "003", "003"), 8, "A", "SEAL", "Good"),
                (("520", "003", "003"), 9, "B", "SEAL", "Good"),
                (("520", "003", "003"), 10, "B", "SEAL", "Good")]
        a, b, *_ = compare(q, rows, fields)
        self.assertEqual(a[0][8:], [0] * 6)
        self.assertEqual(b[0][8:], [1] * 6)
        self.assertEqual(len(b[1]), 2)
        self.assertEqual(next(completions(q, rows))[4:], [0, 1, "520 (1)"])

    def test_exclusion_union(self):
        fields = {4: [{"cult": "S017"}], 5: [{"cult": "SAN"}]}
        cat = {1: {"cult": "S390"}, 2: {"cult_object": "S520"}, 3: {"cult": "Fish"}}
        self.assertEqual(set(dict(separate(fields, cat))), {1, 2, 4})

    def test_layout_control_never_adds_threes(self):
        self.assertEqual(total(("003", "003")), 6)
        self.assertEqual(total(("016",)), 6)
        self.assertIsNone(total(("033",)))
        self.assertIsNone(total(("003", "002")))
        rows = [(("390", "003", "003"), 1, "B", "SEAL", "Fine"),
                (("390", "016"), 2, "A", "SEAL", "Fine")]
        groups = list(layouts(rows, {i: [{"cisi": "-"}] for i in [1, 2]}))
        self.assertEqual([row[-1] for row in groups], ["", ""])

    def test_repeated_fields_and_identical_seals(self):
        fields = {i: [{"symbol": "Goat:1", "site": "A"}] for i in (1, 2)}
        rows = [(("390", "004"), k, "A", "SEAL", "Fine") for k in (1, 1, 2)]
        values = {row[0]: row[3:7] for row in animals(rows, fields) if row[1] == "390"}
        self.assertEqual(values, {"object": [2] * 4, "design": [1] * 4})


if __name__ == "__main__":
    unittest.main()
