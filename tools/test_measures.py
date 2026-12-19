import unittest
from decimal import Decimal as D

from measures import (archive, compare, fits, groups, hist, inch, local, neighbours,
                      pair_runs, source, tablets)


def example(k, label='H-815', n=2, medium='TAB:B', text='520 072 219'):
    return (k, label, medium, 'Good', 'complete', 'hexagonal', 'FTrench VI',
            'other', n, '700 03' + str(n), text, text)


class MeasureTests(unittest.TestCase):
    def test_inclusive_exact_threshold(self):
        self.assertTrue(fits(D('54.252'), D('54.80')))
        self.assertFalse(fits(D('54.25'), D('54.80')))
        self.assertTrue(fits(D('40.402'), D('40.80')))
        self.assertEqual(hist([D('40.402'), D('27.4')], D('13.70'), 1), (0, 1, 0, 0, 0, 0))

    def test_inches(self):
        self.assertEqual(inch('-12.58 ft'), 151)
        self.assertEqual(inch('-10.25 ft'), 123)
        self.assertIsNone(inch('-15..25 ft'))
        self.assertIsNone(inch('-16.9 ft'))
        self.assertIsNone(inch('- -'))

    def test_filter_grid_layer_and_depth_separately(self):
        data = {'room-grid': '-P11/1', 'depth': '-3.0 ft', 'phase': 'Stratum II'}
        obj = dict(trench='VI', grid='P11/1', inches='40', field='x',
                   layer='II', state='listed', grams='26.5')
        finds = [obj, dict(obj, trench='I'), dict(obj, grid=''),
                 dict(obj, layer='IV', inches='36', grams='27.4')]
        cases = list(local({1: [data]}, [example(1)], finds))
        self.assertEqual(cases[0][15:17], (2, 1))
        a, b = compare(cases, finds)
        self.assertEqual(a[9:12], (-4, 0, 1))
        self.assertEqual(b[9:12], (0, 1, 0))
        self.assertEqual((a[-1], b[-1]), (0, 1))

    def test_never_pool_unrelated_groups(self):
        finds = [dict(field='a', grams='13.7')] * 3 + [dict(field='b', grams='13.7')]
        seq = list(groups(finds))
        self.assertEqual(len(seq), 7)
        self.assertEqual([r[-1] for r in seq].count('3'), 1)
        self.assertNotIn('4', [r[-1] for r in seq])

    def test_neighbours_ignore_tags_but_keep_other_field_and_medium(self):
        rows = [example(1704), example(1257), example(3, n=3),
                example(4, medium='TAB:I'), example(5, text='400 740 176')]
        keys = 'material symbol horizontal(mm) vertical(mm) area-section room-grid depth phase'
        fields = {k: [dict.fromkeys(keys.split(), str(k))] for k in (1704, 1257)}
        self.assertEqual([r[0] for r in neighbours(fields, rows)], [1704, 1257])
        self.assertEqual([r[4] for r in tablets(rows) if r[2] == 'both'][:2], [5, 4])

    def test_overlapping_sources_and_check(self):
        self.assertEqual(source('Further Excavations, Table X.'), 'MD_Table_X')
        self.assertEqual(source('Further Excavations, Appendix I.'), 'MD_Appendix_I')
        with self.assertRaises(ValueError):
            archive(b'<weights/>')

    def test_pair_choices_use_each_row_once(self):
        rows = list(pair_runs(list(map(D, ('13.7', '13.7', '27.4', '26.8')))))
        self.assertEqual([r[6] for r in rows], [1, 4, 1, 1, 2, 0])
        self.assertEqual([r[7] for r in rows], [1, 2, 0, 1, 2, 0])
