"""Study 134. Enumerate two small exact tests and check field boundaries."""
import unittest
from nets import (blocks, CARRY, compare, convolution, FISH, gaps, lines, motif, OPEN,
                  opposite, pmf, test as evaluate)


class Nets(unittest.TestCase):
    def test_finite_draws_and_joint(self):
        self.assertEqual(pmf(4, 2, 2), {0: 1/6, 1: 4/6, 2: 1/6})
        self.assertEqual(convolution(pmf(2, 1, 1), pmf(2, 1, 1)), {0: .25, 1: .5, 2: .25})
        self.assertEqual(evaluate([(2, 1, 1, 0), (2, 1, 1, 1)]), (2, 2, 1, 1, .75, .75))

    def test_fish_is_ineligible_and_copies_do_not_multiply(self):
        data = [(('156', '003', '220'), k, 'A', 'SEAL', 'Fair') for k in (1, 2)]
        data += [(('220', '803', '705'), 3, 'A', 'SEAL', 'Fine'),
                 (('740', '001', '230'), 4, 'A', 'SEAL', 'Poor')]
        groups = lines(data)
        self.assertEqual(len(groups), 3)
        self.assertEqual(list(blocks(groups, CARRY, FISH)), [('A', 'SEAL', 3, 1, 2, 1, 1, 1)])
        self.assertEqual(evaluate(blocks(groups, CARRY, FISH, True)), (1, 0, 0, 0, 1, 1))
        self.assertEqual(evaluate(blocks(lines(data, True), CARRY, FISH)), (1, 0, 1, 1, 1, 1))

    def test_matching_and_reduction(self):
        rows = [('A', 'TAB', ('151', '740', x)) for x in ('221', '222')]
        rows += [('A', 'TAB', ('154', '740', '860')), ('B', 'TAB', ('151', '740', '231'))]
        self.assertEqual(evaluate(compare(rows, OPEN, 'figures'))[:4], (1, 1, 0, .6667))
        self.assertEqual(evaluate(compare(rows, OPEN, 'reduced')), (1, 1, 0, .5, .5, 1))
        self.assertEqual(evaluate(compare(rows, FISH, 'figures')), (1, 0, 0, 0, 1, 1))

    def test_whole_pairs_and_quality(self):
        field = ('151', '740', '231')
        rows = [(field, 1, 'A', 'TAB', 'Good'), (field, 2, 'B', 'SEAL', 'Fair'),
                (('151', '231'), 3, 'A', 'SEAL', 'Poor'),
                (('231', '151'), 4, 'A', 'SEAL', 'Fair')]
        a, b = gaps({3: [{'cisi': 'X'}]}, rows)
        self.assertEqual(a[2:], ('1 2', '740', 1, '151 231', '3', 'X'))
        self.assertEqual(b[-2:], ('', ''))

    def test_reverse_in_either_order(self):
        src = {'type': 'TAB:B', 'condition': 'Good', 'cisi': 'X', 'shape': 'prism'}
        fields = {k: [src, src] for k in range(4)}
        rows = []
        for k, reverse in enumerate([('034', '700'), ('700', '034'),
                                     ('700', '004'), ('700', '034', '031')]):
            rows.append((reverse, k, 'Harappa', 'TAB', 'Good'))
            rows.append((('151', '740', '231'), k, 'Harappa', 'TAB', 'Good'))
        a, b = opposite(fields, rows)
        self.assertEqual(a[6:], ('034', 1, 1, 1))
        self.assertEqual(a[6:], b[6:])

    def test_same_key_different_sides(self):
        rows = [(('156', '003'), 1, 'A', 'TAB', 'Good'), (('220',), 1, 'A', 'TAB', 'Good')]
        self.assertEqual(evaluate(blocks(lines(rows), CARRY, FISH)), (1, 0, 0, 0, 1, 1))
        self.assertEqual(motif(dict(symbol='None', shape='fish')), 'fish_shape')
        self.assertEqual(motif(dict(symbol='Fish', shape='rectangular')), 'fish')
