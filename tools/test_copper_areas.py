import unittest
from collections import Counter
from itertools import combinations
from math import comb

from copper_areas import concentration, tables, ROOT


class CopperAreasTest(unittest.TestCase):
    def test_exact_subsets(self):
        pool = 'AAAABBBCC'
        for n in range(2, 6):
            subsets = list(combinations(pool, n))
            scores = [sum(comb(z, 2) for z in Counter(u).values()) for u in subsets]
            for sample in subsets[::5]:
                value, pairs, mean, p = concentration(Counter(pool), Counter(sample))
                self.assertEqual(mean, round(sum(scores)/len(scores), 3))
                self.assertEqual(pairs, comb(n, 2))
                self.assertEqual(p, round(sum(s>=value for s in scores)/len(scores), 6))

    def test_unread_record(self):
        (_, _, inventory), (_, _, results) = tables(ROOT/'data')
        self.assertEqual(len(inventory), 255)
        data = {row[1]: row for row in inventory if row[1]}
        self.assertEqual(data['M-532'][-2:], ('', 0))
        self.assertEqual(data['M-1482'][-2:], ('+740-923-033-706+', 1))
        self.assertEqual([data[a][6] for a in ('M-538', 'M-539','M-528','M-1541')], [0]*4)
        self.assertEqual([r[6:8] for r in results if r[0]=='agreement' and r[1] in ('Hare','Elep')],
                         [(31,55),(28,36)])
