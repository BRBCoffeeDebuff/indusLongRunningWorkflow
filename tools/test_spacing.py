import unittest

from fractions import Fraction
from spacing import allocation, examples, geometry, pool, top_three


def at(line):
    return [(g, x, end) for q, i, g, x, end in examples([tuple(line.split())])]


class Spacing(unittest.TestCase):
    def test_same_object_supplies_two_positions(self):
        self.assertEqual(at('390 015 002 861'),
                         [('fork-stack', '002', False), ('fork-stack-pair', '861', True)])
        self.assertEqual(at('390 004 002 705 127'), [('fork-row-pair', '705', False)])
        self.assertEqual(at('405 035 002 861'), [('fork-tall-pair', '861', True)])
        self.assertEqual(at('390 016'), [])
        self.assertEqual(at('002 817'), [])

    def test_no_fork_in_reference_set(self):
        data = [('151', '002', '893'), ('390', '002', '125'),
                ('151', '002', '125', '408'), ('151', '002', '817')]
        self.assertEqual(top_three(data), ['817', '893'])
        self.assertEqual(at('154 003 002 817')[-1], ('other-row-pair', '817', True))

    def test_no_double_count_of_repeated_lines(self):
        q = ('390', '004', '002', '817')
        data = [(q, 1, 'A', 'SEAL', 'Good'), (q, 2, 'B', 'SEAL', 'Fair'),
                (q, 3, 'A', 'TAB', 'Poor'), (q, 4, 'C', 'SEAL', 'Poor')]
        self.assertEqual(pool(data, 'seal'), {q: {1, 2}})
        self.assertEqual(pool(data, 'seal', 'B'), {q: {1}})
        self.assertEqual(pool(data, 'field'), {q: {3}})
        self.assertEqual(len(list(examples(pool(data, 'all')))), 1)

    def test_conditional_reference(self):
        self.assertEqual(allocation([(6, 5, 1, 0), (2, 1, 5, 0)]), Fraction(4, 49))
        self.assertEqual(allocation([(2, 1, 2, 1)]), Fraction(5, 6))
        self.assertEqual(allocation([(0, 0, 0, 0), (2, 0, 2, 0)]), 1)

    def test_signed_offset(self):
        self.assertEqual(geometry([10, 16, 22], [14, 18]), (0, 6))
        self.assertEqual(geometry([10, 16, 22], [26, 30]), (12, 6))
        self.assertEqual(geometry([14, 18], [2, 6]), (-12, 4))
        with self.assertRaises(ValueError):
            geometry([10, 10], [50, 60])
