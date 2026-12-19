import unittest
from itertools import combinations
from collections import Counter

from pots import allocation, convolve, evaluate, exchanges, neighbours, position, window


def field(text):
    return dict(id='1', cisi='H-1', condition='Fair', complete='Y', type='TAB:I',
                site='Harappa', text=text)


class PotTests(unittest.TestCase):
    def test_match_weight(self):
        for n in range(1, 7):
            for x in range(n + 1):
                for y in range(n + 1):
                    expected = Counter(sum(z < x for z in choice) for choice in combinations(range(n), y))
                    self.assertEqual(allocation(n, x, y), expected)
        self.assertEqual(convolve({0: 2, 1: 1}, {0: 4, 1: 1}), {0: 8, 1: 6, 2: 1})

    def test_control_blocks_cross_technique_placement(self):
        groups = {('TAB:I', ('220',), ('220', '700')): {1, 2},
                  ('TAB:B', ('400',), ('700', '033')): {3}}
        self.assertEqual(list(evaluate(groups, False))[-1][-3:], (1, 1, 2))
        self.assertEqual(list(evaluate(groups, True))[-1][-3:], (1, 1, 1))

    def test_join_across_slash_fails(self):
        self.assertEqual(list(neighbours({1: [field('+220/700+')]})), [])
        self.assertEqual(len(list(neighbours({1: [field(']220-700[')]}))), 1)

    def test_exchange_and_context(self):
        rows = {311: [field('+700-220-004+'), field('+767-220-416+')],
                2: [field('+760-220-416+'), field('+220-700-004+')]}
        self.assertEqual(list(exchanges(rows, False)), [])
        record, = list(exchanges(rows, True))
        self.assertEqual(record[1:5], ('760 220 416', '220 700 004', '700 220 004', 0))

    def test_window_boundaries(self):
        g = [[i*32+j for j in range(32)] for i in range(10)]
        self.assertEqual(len(window(g)), 224)
        self.assertEqual(window(g, -2, -1)[0], 0)
        self.assertEqual(window(g, 2, 1)[-1], 319)

    def test_grid(self):
        self.assertEqual(position('I', 1), (5, 0))
        self.assertEqual(position('H', 21), (4, 0))
        self.assertEqual(position('I', 19), (8, 3))
