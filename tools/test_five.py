"""Checks for Study 108, independent of the input archives."""
from collections import Counter
from decimal import Decimal
import unittest

from five import holdouts, neighbors, seals, simulate, votes, windows


class TestFive(unittest.TestCase):
    def test_distinct_and_fork_exclusion(self):
        rows = [(('031', '032', '171'), k, 'Harappa', 'TAB', 'Fair') for k in (1, 2)]
        rows += [(('035', '171'), 375, 'Harappa', 'TAB', 'Good'),
                 (('035', '171'), 100, 'Harappa', 'SEAL', 'Good')]
        result = list(votes(rows))
        self.assertIn(['Harappa_tablets', 1, '171', -1, '032', 1, 1], result)
        self.assertIn(['outside_fork', 1, '171', -1, '035', 1, 2], result)

    def test_predict_without_same_site_or_same_design(self):
        rows = [((x, '171'), i, s, 'TAB', 'Good') for i, (s, x) in enumerate(
            [('A', '035'), ('A', '033'), ('B', '035'), ('B', '032'), ('Unknown', '033')])]
        self.assertIn([0, 'A', '035 171', '171', '035', '032', 1, 0], list(holdouts(rows)))

    def test_tied_prediction(self):
        rows = [((x, '171'), i, s, 'TAB', 'Good') for i, (s, x) in enumerate(
            [('A', '035'), ('B', '033'), ('B', '032')])]
        self.assertIn([0, 'A', '035 171', '171', '035', '032 033', 2, 0], list(holdouts(rows)))

    def test_locus_and_level(self):
        a = dict(area='DK', section='G.(S)', block='1', house='I', room='74', depth=Decimal('-18.5'))
        rows = [a, dict(a, depth=Decimal('-18.6')), dict(a, section='G.(N)'),
                dict(a, room='75'), dict(a, depth=Decimal('-18.39'))]
        self.assertEqual(list(neighbors(rows, Decimal('0.1'))), [(0, 1)])

    def test_reassign_whole_records(self):
        a = dict(area='DK', section='G.(S)', block='9', symbols={'130', '002'})
        b = dict(a, symbols={'130', '035'})
        c = dict(a, block='1', symbols={'745', '035'})
        d = dict(a, block='1', symbols={'745', '035'})
        rows = [a, b, c, d]
        freq = Counter(s for r in rows for s in r['symbols'])
        self.assertEqual(simulate(rows, [(0, 1), (1, 2), (2, 3)], 'block', freq, 2, 20),
                         [2, 20, 20, 1, 2])

    def test_multiple_fields_and_damaged_lines(self):
        row = dict(text='+000-130-130-999/002-035[', id='1.1', cisi='A',
                   site='Mohenjo-daro', type='SEAL:S', condition='Poor')
        faces = {1: [dict(row, **{'excavation-idno': 'DK1'})]}
        cat = {1: dict(row, area='DK', section='G. (S)', block='1', house='I', room='74',
                       depth='-1.0', excavation='DK1', id_no='1', period='', phase='',
                       symbol='', text_condition='Poor', text_code='+000-130-130-999+')}
        self.assertEqual([r[-1] for r in windows(faces)], ['+000-130-130-999', '002-035['])
        self.assertEqual(list(seals(faces, cat, 'graded')), [])
        self.assertEqual(list(seals(faces, cat, 'other')), [])
        self.assertEqual(next(seals(faces, cat, 'catalog'))['symbols'], {'130'})
        self.assertEqual(next(seals(faces, cat, 'faces'))['symbols'], {'130', '035', '002'})


if __name__ == '__main__':
    unittest.main()
