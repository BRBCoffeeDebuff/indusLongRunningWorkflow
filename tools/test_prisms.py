import unittest

from prisms import arrangement, batch, predict, score, sections, transfer, trials


class Prisms(unittest.TestCase):
    def test_layout(self):
        for a, b in [('T', 'B'), ('U', 'D')]:
            self.assertEqual(arrangement('R', a), arrangement('L', b))
            self.assertEqual(arrangement('R', b), 'L')
            self.assertEqual(arrangement('?', b), '?')
            self.assertEqual(arrangement('R', '?'), '?')

    def test_lot_not_face_total(self):
        fields = {1: [dict(text='+220-700-004+'), dict(text='+003-156+')],
                  2: [dict(text='+034-700+')]}
        self.assertEqual(batch(fields, 'sample', 'all', [1, 2])[2:7], (2, 0, 0, 2, 0))

    def test_holdout(self):
        items = [dict(group='1', row='middle', shape='D'),
                 dict(group='2', row='bottom', shape='D'),
                 dict(group='3', row='bottom', shape='U')]
        self.assertEqual(predict(items, '3', 'row'), 'tie')
        self.assertEqual(predict(items, '3', 'shape'), 'D')
        self.assertEqual(predict(items, '1', 'row'), 'bottom')
        self.assertEqual(score('tie', 'absent'), 0)
        self.assertEqual(score('tie', 'U'), .5)

    def test_missing_and_disputed(self):
        def row(g, place, four='U'):
            return dict(group=g, middle=place, count=4 if four == 'U' else 3,
                        four=four, location='clump')
        rows = [row('1', 'U'), row('2', 'D'), row('3', 'D', 'absent'), row('3', '?')]
        def result(variant, assumption):
            return list(trials(rows, 'series', variant, assumption))[-1]
        self.assertEqual(result('catalogue', '?')[-2:], (0, 0))
        self.assertEqual(result('common', '?')[-2:], (.5, 1))
        self.assertEqual(result('omit', '?')[4], 0)
        self.assertEqual(result('catalogue', 'D')[-2:], (.5, 1))

    def test_repeated_row_and_partial(self):
        field = {'site': 'Harappa', 'cisi': 'H-X', 'shape': 'prism', 'type': 'TAB:I',
                 'sides': '3', 'cross-section': 'triangular'}
        inputs = {k: [field]*3 for k in range(4)}
        full = [(('700', '033'),), (('033', '700'),), (('120',),)]
        rows = [(seq, k, 'Harappa', 'TAB', 'Good') for k in inputs
                for seq, in (full if k != 1 else full[:2])]
        entries = list(transfer(inputs, rows, {3}))
        self.assertEqual(len(entries), 3)
        self.assertEqual(entries[0][6:9], ('3 3', 0, 1))
        self.assertEqual(entries[1][5], 0)
        self.assertIn((3, 3, 'design', 1, 0, 1), list(sections(entries)))
        self.assertIn((3, 3, 'intact_text', 2, 0, 2), list(sections(entries)))
