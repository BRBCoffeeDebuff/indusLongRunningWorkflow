import unittest
from itertools import combinations

from metal import LINE, METALS, PAIR, compare, distribution, frames, has, masses, metrics, overlap, runs, sizes


class MetalTest(unittest.TestCase):
    def test_breaks(self):
        for text in ['+740/821+', '+740-000-821+', '+740[821+', '+740-999-821+']:
            self.assertFalse(has(runs([{'text':text}]), PAIR))
        self.assertTrue(has(runs([{'text':'+740-821['}]), PAIR))
        self.assertEqual(overlap(LINE[::-1]), 1)
        self.assertEqual(overlap(('004',)+LINE[1:4]), 3)

    def test_design_and_edge(self):
        seqs = [PAIR, PAIR, PAIR+('004',), ('740','820'), ('821',)]
        clean = [(q, k, 'site', 'TAB', 'Good') for k, q in enumerate(seqs)]
        self.assertEqual(next(distribution(clean))[2:5], [3, 2, 1])
        rows = list(frames({}, clean))
        self.assertEqual(rows[1][2:], [1, 1, 1, 1, '740-821'])

    def test_sizes(self):
        def seal(k, dim, text, state='complete'):
            return [{'type':'SEAL:S', 'cisi':str(k), 'site':'x', 'text':text,
                     'horizontal(mm)':str(dim), 'vertical(mm)':'1', 'condition':'Good',
                     'preservation':state}]
        fields = {1:seal(1,12,'+740-821+'), 2:seal(2,12,'+740-820+'),
                  3:seal(3,8,'+120-001-320+', 'chipped'), 2221:seal(2221,29,'+821+')}
        result = {(r[0],r[5]):r for r in sizes(fields)}
        self.assertEqual(result['measured','codes_1'][6:], [2,10,1,1,75])
        self.assertEqual(result['measured','expanded_0'][6:], [1,8,1,0,100])
        self.assertEqual(result['intact','codes_1'][6:], [1,12,0,1,50])

    def test_concentration_and_missing_material(self):
        def metals(cu, sn):
            return dict.fromkeys(METALS, 0) | {'Cu':cu,'Sn':sn}
        a = {'x':metals(90,10), 'y':metals(45,5)}
        self.assertEqual(metrics(['x','y'], a), [5,0,50,0])
        room = [{'dk':k,'units':str(n),'grams':str(g)}
                for k,n,g in [('7535',20,100),('other',5,50)]]
        self.assertEqual(list(masses(room,{'7535':a['x']}))[1][4:-1], [25,2,45,5,'',''])

    def test_combination_counts(self):
        keys = list('abcdefg')
        room = [{'dk':i,'tool':'1','register':('bronze' if i<'d' else 'copper')} for i in keys]
        hits = {'a','b','g'}
        at_least = sum(len(set(x)&set('abc'))>=2 for x in combinations(keys,3))
        self.assertEqual(next(compare(room, {}, hits))[2:], [3,2,4,1,at_least,35])


if __name__ == '__main__':
    unittest.main()
