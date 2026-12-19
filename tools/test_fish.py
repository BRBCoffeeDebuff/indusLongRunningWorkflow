import unittest

from fish import adjacent, contrasts, figure_ids, fish_fields, joins, matched, screens, six, trims


def field(text, grade='Fair', label='H-1', exc=''):
    return dict(text=text, condition=grade, cisi=label, site='Harappa', type='TAB:B',
                complete='Y', **{'dir.': 'R/L', 'excavation-idno': exc})


class FishTests(unittest.TestCase):
    def test_order_and_line_boundaries(self):
        self.assertEqual(adjacent('+016-220/004-220+', '220'), set())
        self.assertEqual(adjacent('+016-220/004-220+', '220', True), {'016', '004'})
        self.assertEqual(adjacent('+220-000-032+', '220', True), set())
        self.assertEqual(adjacent('+220-004-002+', '220'), {'004'})

    def test_no_count_on_another_object_or_the_same_face(self):
        data = {1: [field('+220-016-700-033+')], 2: [field('+033-700+')]}
        self.assertEqual(list(contrasts(data)), [])
        self.assertEqual(list(fish_fields(data))[0][-1], '')

    def test_coverage_and_copy_control(self):
        pair = [field('+220-016+'), field('+033-700+')]
        worn = [field('+000-220-032+'), field('+700-003-200+')]
        rows = list(contrasts({1: pair, 2: pair, 3: worn, 4: [field('+002-220+'), field('+700-034+')]}))
        stats = {r[0]: r[2:6] for r in screens(rows) if r[1] == '220'}
        self.assertEqual(stats['after'], (3, 2, 2, '3'))
        self.assertEqual(stats['beside'], (4, 3, 2, '3 4'))
        self.assertEqual(stats['fair_plus'], (2, 1, 1, '3'))
        self.assertEqual(stats['isolated_cup'], (2, 1, 1, '3'))

    def test_controls_use_same_tablet_type_and_order(self):
        pair = [field('+220-016+'), field('+033-700+')]
        other = [field('+740-032+'), field('+034-700+')]
        ctrl = [field('+740-032+'), field('+700-033+')]
        data = {1: pair, 2: pair, 3: other, 4: ctrl}
        group = {r[2:4]: r[4:9] for r in matched(data) if r[0] == 'fair_plus'}
        self.assertEqual(group, {('before', 'fish'): (1, 0, 0, 1, 0),
                                 ('before', 'other'): (1, 0, 0, 0, 1),
                                 ('after', 'other'): (1, 0, 0, 1, 0)})

    def test_six_window_respects_lines(self):
        record = field('+016-220-382/016-220/520+')
        self.assertEqual([r[-1] for r in six({1: [record]})], ['016 220 382', ''])

    def test_crosswalk_uses_numbers_independently(self):
        a = field('+220+', label='H-111')
        b = field('+016+', label='H-1734', exc='H95-4450-31Figure 39.11')
        js = {1: dict(site='Harappa', type='POT:T:s', cisi='<H-1734  ', excavation='H95-2526',
                      text_code='+016+', id_no='')}
        self.assertIn('label', next(joins({1: [a]}, js))[-1])
        rows = list(figure_ids({1: [a], 2: [b]}, js))
        self.assertEqual(rows[-2][5], '1')
        self.assertEqual(rows[-1][3], '2')

    def test_two_remainders_together(self):
        data = {1: [field('+700-033-091+'), field('+700-033-388+')],
                2: [field('+388+', 'Poor'), field('+091+', 'Poor')],
                3: [field(']091+'), field(']388+')]}
        complete = [(tuple(r['text'][1:-1].split('-')), k, '', 'TAB', r['condition'])
                    for k, rr in data.items() if k != 3 for r in rr]
        rows = [r for r in trims(data, complete) if r[6] == '700 033']
        self.assertEqual([r[9] for r in rows], ['2', ''])
        self.assertEqual([r[-1] for r in rows], ['3', '3'])
