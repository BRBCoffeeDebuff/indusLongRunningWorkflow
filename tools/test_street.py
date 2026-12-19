import unittest

import street


def entry(text, name='Test', motif='-', medium='TAB:B'):
    return dict(site='Harappa', type=medium, text=text, cisi=name, symbol=motif,
                condition='Fair', **{'cross-section': 'triangular'})


def record(key, *fields):
    return [(tuple(q.split()), key, 'Harappa', 'TAB:B', 'Fair') for q in fields]


class TestStreet(unittest.TestCase):
    def test_surviving_boundaries_do_not_fill_gaps(self):
        self.assertEqual(street.closed(entry('+400-740-000+')), ('400', '740', '000'))
        for raw in (']400-740+', '+400-740[', '+4-740+', ''):
            self.assertFalse(street.closed(entry(raw)))

    def test_pair_categories(self):
        for end, result in [('791', '791'), ('792', '792'), ('832 832', 'split'),
                            ('832 000', 'partial'), ('000 832', 'partial'),
                            ('832', ''), ('791 740', ''), ('', '')]:
            self.assertEqual(street.paired(tuple(end.split())), result)

    def test_pair_and_strokes_must_be_on_different_fields(self):
        fields = {1: [entry('+400-740-032-700+')],
                  2: [entry('+400-740-000-832-000+'), entry('+032-700+')],
                  3: [entry('+400-740-791+', medium='SEAL')]}
        rows = list(street.profiles(fields))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][4:7], (1, 1, 'partial'))

    def test_no_vote_from_identical_lines(self):
        fields = {k: [entry('')] for k in (1, 2)}
        clean = record(1, '400 740 176 791') + record(2, '400 740 176 791')
        self.assertEqual([r for r in street.masks(fields, clean) if r[0] == 'paired'],
                         [('paired', '176', '400 740 176 791', '1 2')])
        self.assertTrue(all(r[-1] == 'skip' for r in street.checks(fields, clean)))

    def test_missing_field_excludes_object_and_mult_excludes_label(self):
        fields = {1: [entry(''), entry('')], 2: [entry('', motif='Mult')],
                  3: [entry('', motif='Gavi+Fish')]}
        clean = [record(k, '400 740 176')[0] for k in fields]
        rows = list(street.motifs(fields, clean))
        self.assertEqual({r[0] for r in rows}, {2, 3})
        out = {r[:3]: r[3:] for r in street.samples(rows)}
        self.assertEqual(out['named', '176', 1][:4], (1, 1, 1, 1))
        self.assertEqual(out['all', '176', 1][:4], (2, 1, 1, 1))

    def test_withhold_all_copies_and_require_consensus(self):
        a, b, c = [q for q, *_ in record(1, '740 033 711 335 575 413',
                                         '033 711 335 575 413', '032 740 335 575 413')]
        self.assertEqual(street.predict([a, a], a, 'tail'), (0, '', 'skip'))
        self.assertEqual(street.predict([a, b, c], a, 'tail'), (2, '711 740', 'skip'))
        self.assertEqual(street.predict([a, b, c], a, 'context'), (1, '711', 'hit'))
        self.assertEqual(street.predict([a, b, c], c, 'tail'), (2, '711', 'miss'))

    def test_one_stroke_group_per_field(self):
        rows = [(i, 'Test', 'Fair', q) for i, q in enumerate((
            '033 / 740 033 711 335 575 413', '031 / 032', '033 / 033 033',
            '033 / 700', '033 033', '033 / 033 / 031', '032 / 032'))]
        self.assertEqual([(r[0], r[4], r[5], r[8]) for r in street.echoes(rows)],
                         [(0, 0, 1, 1), (1, 0, 0, 0), (6, 1, 0, 1)])

    def test_companion_does_not_use_internal_or_ambiguous_counts(self):
        rows = [(i, 'A', 'Fair', design) for i, design in [
            (1, '033 700 / 400 740 176'), (2, '700 032 690 / 176'),
            (3, '700 032 / 700 033'), (548, '400 740 176 791 / 700 032')]]
        self.assertEqual([r[:6] for r in street.companions(rows)], [(1, 'A', 'Fair', 1, 1, '033')])

    def test_measurement(self):
        row = dict(left=20, right=120, zero=50, stop=150, mm=10,
                   oval1_left=50, oval1_right=60, oval2_left=69, oval2_right=81)
        self.assertEqual(street.measure(row), (10, 2, 1.8, 2.2))
        with self.assertRaises(ValueError):
            street.measure(dict(row, stop=0))


if __name__ == '__main__':
    unittest.main()
