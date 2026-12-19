import unittest
from pathlib import Path

from gaps import assembly, bands, limits, ratio, slant, tables


class GapTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        path = Path(__file__).resolve().parents[1] / 'data'
        cls.db = {name: [dict(zip(header.split(), r, strict=True)) for r in records]
                  for name, header, records in tables(path)}

    def test_sensitivity(self):
        self.assertEqual(ratio([0, 2, 6]), 2)
        self.assertEqual(ratio([0, 4, 6, 8]), 2)
        self.assertEqual(limits([0, 10, 20], 1), (1.0, 1.5))
        with self.assertRaises(ValueError):
            ratio([5, 7, 7])

    def test_selection(self):
        main = [r for r in self.db['spacing'] if r['source'] == 'drawing']
        self.assertEqual(len(main), 36)
        four = [r for r in main if r['face'] == 'open']
        self.assertEqual(len(four), 17)
        self.assertNotIn('H-2238', {r['cisi'] for r in four})
        self.assertEqual([r['item'] for r in four if r['ratio'] > 1.5], ['3', '11', '16'])
        self.assertEqual([r['cisi'] for r in self.db['spacing'] if r['low1'] > 1.5], ['H-2207'])

    def test_drawing_only(self):
        self.assertEqual([r[4] for r in bands() if r[:2] == ('18', 'open')], [4, 2, 4])
        self.assertEqual({r['relative_span'] for r in self.db['spans']}, {0.325, 0.2188})

    def test_slants(self):
        self.assertEqual(slant([1, 4, 7], [3, 6, 9], 5)[5], 0)
        self.assertEqual(slant([1, 5, 8], [3, 5, 8], 5)[5], 0.4)
        data = self.db['slants']
        self.assertEqual(sum(r['sample'] == 'control' for r in data), 11)
        self.assertEqual([r['cisi'] for r in data if abs(r['difference']) > 0.20],
                         ['H-301', 'H-988'])

    def test_new_pair(self):
        self.assertEqual(assembly({1, 2}, {2}, {(1, 2): [3]}), [])
        self.assertEqual(assembly({1}, {2}, {(1, 2): [3]}), [(1, 2, [3])])
        pairs = [r for r in self.db['pairs'] if r['same'] and r['candidates']]
        self.assertEqual(len(pairs), 8)
        r, = [r for r in pairs if r['hits']]
        self.assertEqual((r['reading'], r['a'], r['b'], r['matches']),
                         ('catalogue', 693, 694, '700 033 | 740 032 840 = H-306'))

    def test_edition_coverage(self):
        old = self.db['editions']
        for sign, split, count in [('93', '032-031', 9), ('94', '031-032', 7)]:
            entries = [r for r in old if r['sign'] == sign]
            self.assertEqual(len(entries), 11)
            self.assertEqual(sum(r['split'] == split for r in entries), count)
        self.assertEqual(sum(r['loops_next'] == '1' for r in old), 6)

    def test_separate_lines(self):
        rows = self.db['seals']
        self.assertEqual(len(rows), 60)
        hits = [r for r in rows if r['target']]
        self.assertEqual({r['site'] for r in hits}, {'Chanhu-daro'})
        self.assertEqual((len(hits), len({r['text'] for r in hits})), (6, 5))
        other = [r['cisi'] for r in rows if r['tall'] and not r['target']]
        self.assertEqual(other, ['H-1662'])
