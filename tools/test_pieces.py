import unittest
from collections import Counter
from itertools import combinations

from pieces import TRIPLE, follow_up, group_table, order_tests, pairs, rates, site_distribution


class PieceTest(unittest.TestCase):
    def test_site_multiplicity(self):
        sites = ['A', 'A', 'B', 'C', 'A', 'C']
        for n in range(len(sites) + 1):
            exact = Counter(map(frozenset, combinations(sites, n)))
            self.assertEqual(site_distribution(sites, n), exact)

    def test_pairs(self):
        self.assertEqual(pairs('1444455'), 7)
        self.assertEqual(pairs('1134'), 1)

    def test_design_count_and_repeated_code(self):
        q = ('001', '480', '003', '480')
        w = ('032', '480')
        self.assertEqual(rates([q, q, w, ('480',)])['480'], (1, 2))

    def test_excluded_fields_respect_dividers(self):
        fields = {1: [{'text': x, 'complete': 'Y'} for x in
                      ['+001/480+', '+001-000-480+', '+001-480+', ']031-480+', ']031-480+', '+002-480/001+']]}
        rows = list(follow_up(fields, [(('001', '480'), 1)]))
        self.assertEqual(rows[0][2:4], [1, 1])
        self.assertEqual(rows[2][2:4], [1, 2])
        self.assertEqual(rows[4][2:4], [1, 1])

    def test_key_and_profile_counts(self):
        def row(q):
            return {'text': '+' + '-'.join(q) + '+', 'cisi': '-'}
        other = ('700', '033')
        fields = {1: [row(TRIPLE), row(other)], 2: [row(other), row(TRIPLE)], 3: [row(TRIPLE)]}
        clean = [(TRIPLE, k, site, 'TAB', 'Fair') for k, site in [(1, 'A'), (2, 'A'), (3, 'Unknown')]]
        self.assertEqual(next(group_table(clean, fields))[2:7], [3, 3, 1, 1, 2])
        extended = clean + [(TRIPLE + ('400',), 4, 'B', 'ROD', 'Fair')]
        tests = list(order_tests(extended))
        self.assertEqual(tests[4][2:5], [3, 1, 1])
        self.assertEqual(tests[5][2:5], [4, 2, 2])
        self.assertTrue(all(r[2] == 0 for r in tests[6:]))
