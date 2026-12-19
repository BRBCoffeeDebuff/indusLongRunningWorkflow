import unittest
from grids import candidates, context_index, edges, exchanges, lengths, opposite


def field(obj, text, status="Y"):
    return {"id": obj, "cisi": obj, "site": "Harappa", "type": "TAB:B", "condition": "Good",
            "symbol": "None", "cult": "None", "text": text, "complete": status}


class GridsTest(unittest.TestCase):
    def test_edges_ignore_short_lines_and_internal_insertions(self):
        f = {k: [field(str(k), "")] for k in range(5)}
        ss = {("740", "752"): {1}, ("740",): {2}}
        tt = {("740", "752"): {1}, ("740", "240", "752"): {2},
              ("740", "752", "240"): {3, 4}, ("240", "740", "752"): {4}}
        out = list(edges(f, ss, tt))
        self.assertEqual([r[2] for r in out], ["first", "last"])
        self.assertEqual(out[1][-1], "3(3) 4(4)")

    def test_different_breaks_and_unreadable_marks(self):
        f = {k: [field(str(k), s, "N")] for k, s in enumerate(
            ("]700-745+", "+700-033[", "]700-000-740+", "]700-034+", "]700/745+"))}
        out = list(exchanges(f, context_index(f, [])))
        self.assertEqual([r[4] for r in out], ["034"])

    def test_expansion_and_marked_pairs_once(self):
        lines = ("415-741", "415-742", "415-001-740", "742", "741")
        fields = {k: [field(str(k), "+" + q + "+")] for k, q in enumerate(lines)}
        index = context_index(fields, [(tuple(q.split("-")), k) for k, q in enumerate(lines)])
        out = list(exchanges(fields, index))
        self.assertEqual([r[3] for r in out].count("marked"), 1)
        self.assertEqual([r[3] for r in out].count("expanded"), 2)

    def test_screening_cannot_repair_a_partial_field(self):
        rows = {3: [field("H", "+700-745+"), field("H", "]700-745+", "N")]}
        actual = list(candidates(rows, {}, [(("700", "745"), 3)]))
        self.assertEqual([r[-2] for r in actual], [1, 0])

    def test_keep_damage_on_opposite_side(self):
        rows = {3: [field("H", "+700-033+"), field("H", "]000-745+", "N")]}
        self.assertEqual(list(opposite(rows, [(("700", "033"), 3, "Harappa", "TAB", "Fair")]))[0][-1], 1)

    def test_both_ends_of_both_spans_move(self):
        self.assertEqual(lengths(44, 26, 2), (22/48, 30/40))
        with self.assertRaises(ValueError):
            lengths(4, 5, 2)
