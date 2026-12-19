import unittest
from collections import Counter
from itertools import combinations, product

from layers import matches, probability, readings, repeated, transfer, unique


def sample(k, area, n, **extra):
    row = dict(key=k, object=f"H-{k}", medium="incised", form="oval", material="Steatite",
               area=area, grade="Fair", field=str(k), companion="400 740 176", strokes=n, level="V",
               report_material="Steatite", report_form="oval", report_level="V", zone="Trench I",
               part="north", report_square="M10/20", inches=144, width_mm=11)
    return {**row, **extra}


class LayersTest(unittest.TestCase):
    def test_pairing_requires_nonempty_equal_reports(self):
        a, b = sample(1, "F", 2), sample(2, "F", 4)
        self.assertEqual(next(matches([a, b]))[9:12], [1, 1, 0])
        self.assertEqual(next(matches([a, dict(b, part="deep")]))[9:12], [1, 0, ""])
        self.assertEqual(next(matches([dict(a, zone=""), dict(b, zone="")]))[9:12], [0, 0, ""])
        self.assertEqual(list(matches([a, dict(b, companion="")])), [])

    def test_one_vote_for_many_copies(self):
        rows = [sample(1, "E", 4), sample(2, "E", 4), sample(3, "F", 3), sample(4, "D", 4)]
        self.assertEqual(len(unique(rows)), 2)
        result = list(transfer(rows))
        self.assertEqual(len(result), 4)
        self.assertEqual(result[0][3:6], [4, 1, 1])
        self.assertFalse(list(transfer(rows[:2])))

    def test_graded_and_material_limits(self):
        a, b = sample(1, "E", 2), sample(2, "F", 4)
        self.assertEqual(len(list(transfer([a, dict(b, grade="Poor")]))), 1)
        self.assertEqual(len(list(transfer([a, dict(b, material="")]))), 2)
        self.assertEqual(len(list(transfer([a, dict(b, field="8650b")]))), 3)

    def test_disputed_counts_do_not_overwrite(self):
        rows = [sample(1, "F", 2), sample(2, "F", 3)]
        variants = list(readings(rows, {1: 3}))
        self.assertEqual([r["strokes"] for r in variants[1][1]], [3, 3])
        self.assertEqual(variants[2][1], rows[1:])
        self.assertEqual(rows[0]["strokes"], 2)

    def test_repeat_ignores_strokes(self):
        self.assertTrue(repeated("400 520 400 353"))
        self.assertFalse(repeated("033 235 033"))

    def test_exact_tail_matches_enumeration(self):
        data = [(5, 2, 3), (6, 4, 2)]
        pools = [[sum(t) for t in combinations([1]*k + [0]*(n-k), d)] for n, k, d in data]
        expected = Counter(map(sum, product(*pools)))
        self.assertEqual(probability(data), {n: v / expected.total() for n, v in expected.items()})
