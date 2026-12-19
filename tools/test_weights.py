import unittest

from weights import (ROUND, area_counts, benchmark, by_shape, changes, family, local_tests,
                     matches, objects, short_field, slot)


def record(name, medium='TAB:I'):
    return dict(cisi=name, type=medium, site='Harappa', condition='Good', shape=ROUND,
                preservation='complete', **{'area-section': 'D-'})


class WeightTests(unittest.TestCase):
    def test_strokes_keep_height_and_multiplicity(self):
        self.assertEqual(slot(('001', '032', '032'), False), (('001', 'T', 'T'), ('032', '032')))
        self.assertEqual(slot(('032', '001'), True)[0], ('S', 'T'))
        self.assertEqual(short_field(('032', '700')), 2)
        for q in (('700', '002'), ('700', '031', '032'), ('700', '032', '740')):
            self.assertEqual(short_field(q), 0)

    def test_count_changes_and_repeated_objects(self):
        fields = {k: [record(str(k))] * 2 for k in range(5)}
        lines = {0: [('032', '760'), ('700', '032')],
                 1: [('700', '032'), ('032', '760')],
                 2: [('033', '760'), ('700', '033')],
                 3: [('033', '760'), ('700', '032')],
                 4: [('032', '760'), ('033', '760')]}
        groups = matches(fields, lines)
        self.assertEqual(len(groups), 1)
        results = list(changes(groups, 'tall'))
        self.assertEqual(sorted(r[-1] for r in results), ['echo', 'one', 'one'])
        self.assertIn('0 1', results[0])
        fields[2].append(record('damaged'))
        self.assertEqual(len(list(changes(matches(fields, lines), 'tall'))), 1)

    def test_split_reverse_and_repeated_slot_excluded(self):
        fields = {k: [record(str(k))] * 2 for k in range(2)}
        lines = {0: [('400', '032'), ('700', '031', '033')], 1: [('700', '032'), ('033', '700')]}
        self.assertFalse(matches(fields, lines, True))
        self.assertFalse(list(objects(fields, lines)))

    def test_shape_exclusions_and_rounding(self):
        self.assertEqual(family(('027', '032', '740', '400')), 'start')
        self.assertEqual(family(('740', '690', '636', '240')), 'box')
        self.assertEqual(family(('740', '690', '111', '240')), 'other')
        fields = {k: [record(str(k))] * 2 for k in range(3)}
        fields[0][0]['shape'] = 'rectangular-rounded'
        lines = {0: [('700', '032'), ('111', '222')],
                 1: [('032', '700'), ('222', '111')],
                 2: [('700', '033'), ('400', '740', '032', '027')]}
        rows = list(objects(fields, lines))
        tests = {r[:4]: r[4] for r in by_shape(rows)}
        self.assertEqual(tests['strict', 'TAB:I', ROUND, 'keys'], 1)
        self.assertEqual(tests['merged', 'TAB:I', ROUND, 'keys'], 2)
        self.assertEqual(tests['merged', 'TAB:I', ROUND, 'designs'], 1)
        self.assertEqual(next(area_counts(rows))[4], 2)

    def test_layer_disagreement_and_different_depth(self):
        r = [0, 'A', '', '', '', '', 'Q31/18', '48', 'II', 2]
        a = dict(grid='Q31/18', inches='48', grams='27.34', field='J576', stratum='II/III')
        candidates = [a, dict(a, inches='49'), dict(a, grid='Q31/13'), dict(a, grams='101.83', stratum='II')]
        hits = [x[-4:] for x in local_tests([r], candidates)]
        self.assertEqual(hits, [(1, 1, 0, 1), (0, 1, 0, 1), (1, 1, 1, 0)])

    def test_inclusive_exact_decimal_distance(self):
        data = [dict(field='J576', grams='27.34')]
        ref = [dict(near_g='27.33 27.34 27.46 27.47', rows='10', group_g_rows='4')]
        result = next(benchmark(data, ref))
        self.assertEqual(result[-3:], (10, 2, '27.34 27.46'))


if __name__ == '__main__':
    unittest.main()
