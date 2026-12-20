"""Check what a repeated sequence and a shared room can actually predict."""
import unittest
from collections import Counter

from crossing import ROOT, assemble, generate, transfer


class CrossingTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables = generate(ROOT / 'data')

    def rows(self, name, **filters):
        keys, data = self.tables[name]
        for raw in data:
            row = dict(zip(keys.split(), raw, strict=True))
            if all(row[k] == v for k, v in filters.items()):
                yield row

    def test_opposite_number(self):
        sample = list(self.rows('matches', quality='all', height='long', carriers='tablets'))
        self.assertEqual([(x['stroke'], x['reverse_strokes'], x['agreeing_designs'])
                          for x in sample], [('032', '034', 0), ('033', '033', 3)])
        self.assertEqual(next(self.rows('objects', key=609))['js_field'], '')

    def test_shared_frames_blocked(self):
        data = [(('740', s, '705'), i, site, 'TAB', 'Fair')
                for i, (site, s) in enumerate([('A','033'), ('B','032'), ('A','034')])]
        self.assertTrue(all(x[5] == 'none' and x[7] == 'none' for x in transfer(data, False)))

    def test_transfer(self):
        for sign, expected in [('705', (60, 57, 0)), ('706', (30, 30, 0)), ('700', (10, 1, 4))]:
            data = list(self.rows('transfer', quality='all', following=sign))
            self.assertEqual((len(data), sum(r['prediction'] == r['actual'] for r in data),
                              sum(r['pooled_prediction'] == r['actual'] for r in data)), expected)

    def test_motifs(self):
        data = list(self.rows('motifs', sign='706', type='TAB'))
        self.assertEqual(Counter(r['symbol'] for r in data), {'Elep':11})
        self.assertEqual(sum(bool(r['reconstructed_from']) for r in data), 3)
        self.assertEqual(len({r['text'].split(' ', 1)[-1] for r in data}), 2)
        self.assertEqual({r['text'][-15:] for r in data}, {'740 923 033 706'})
        self.assertEqual([r['cisi'] for r in self.rows('motifs', sign='705', symbol='Elep')], ['M-1155'])

    def test_room(self):
        self.assertEqual(list(assemble('abcde', 'de', {'abcde'})), [])
        self.assertEqual(list(assemble('abc', 'fdeg', {'abcde'}, True)), [])
        rows = self.rows('room_checks', quality='all', target='complete',
                         pair_position='any', location='same_room')
        self.assertEqual([(r['pairs'], r['matched']) for r in rows], [(122,1), (40,0), (121,0)])
        matches = self.rows('assembled', quality='all', target='complete', pair_position='any')
        self.assertEqual(Counter(r['text'] for r in matches), {'740 390 590 033 705':27})

    def test_doubtful_ending(self):
        ends = list(self.rows('endings', quality='all'))
        self.assertEqual((len(ends), sum(r['remaining'] == 0 for r in ends)), (56, 5))
        self.assertEqual(sum(r['remaining'] == 1 and r['next_sign'] == '220' for r in ends), 1)
