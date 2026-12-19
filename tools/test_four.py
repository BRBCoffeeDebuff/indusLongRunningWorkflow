import unittest
from collections import defaultdict
from pathlib import Path

from boundaries import read
from four import endings, link, local, overlaps, parallels, rates, runs, spacing, substitutions


class FourTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.f, _, lines = read(Path(__file__).resolve().parents[1] / 'data')
        cls.d = defaultdict(list)
        for q, k, *_ in lines:
            cls.d[k].append(q)
        cls.records = list(link(cls.f))

    def test_no_partial_or_mixed_runs(self):
        self.assertEqual(list(runs(('700', '031', '033'), '03')), [(('700', '*'), (1, 3))])
        self.assertFalse(list(runs(('031', '031', '031'), '03')))
        self.assertFalse(list(runs(('033', '034'), '03')))
        self.assertEqual(list(runs(('031', '003'), '03')), [(('*', '003'), (1,))])

    def test_companions(self):
        pairs = [r for r in substitutions(self.f, self.d, True) if r[-2]]
        self.assertEqual({r[5] for r in pairs}, {'H-1899', 'H-2207', 'H-1879'})
        self.assertEqual({r[8] for r in pairs}, {4})
        fish, = [r for r in pairs if r[5] == 'H-2207']
        self.assertEqual(set(fish[-1].split()), {'H-2208', 'H-2204'})
        self.assertIn('H-303=3', fish[-2])
        stored = list(substitutions(self.f, self.d, False))
        self.assertEqual([r[-1] for r in stored if r[5] == 'H-2207'], ['H-2204'])

    def test_spacing(self):
        self.assertEqual([r[0] for r in spacing() if r[-1] > 1], ['10.06'])

    def test_accession_and_reciprocity(self):
        self.assertEqual(len(self.records), 32)
        self.assertEqual(self.records[-1]['key'], 715)
        self.assertEqual(overlaps(('a', 'b', 'c'), ('b', 'a')), ('a', 'b'))
        matches = list(parallels(self.records, self.d))
        self.assertEqual([m[6] for m in matches if m[2] == '10.02'], [3, 3, 3, 2])
        self.assertEqual([m[0] for m in matches if m[2] == '12.08' and m[-1]], ['10.05'])
        self.assertFalse(any(m[6] for m in matches if m[2] == '12.08'))

    def test_dump(self):
        r, = [r for r in local(self.records) if r[:2] == ('dump', '137')]
        self.assertEqual(r[2:5], (18, 12, 3))
        self.assertEqual(r[-3:], ('4429', 136, 816))

    def test_restorations(self):
        edges = list(endings(self.f, self.d))
        self.assertNotIn(648, [r[1] for r in edges])
        stats = {(a, b): c for a, b, *c in rates(edges)}
        self.assertEqual(stats['034', 'paired'], [76, 75, 54, 53, 'H-244'])
        self.assertEqual(stats['034', 'incised'][:4], [44, 44, 28, 28])
        self.assertEqual(stats['034', 'other_incised'][:4], [43, 43, 27, 27])
        self.assertEqual(stats['137', 'paired'], [6, 5, 4, 3, 'H-2105'])
        self.assertEqual(stats['034', 'whole_line'][:2], [111, 108])
