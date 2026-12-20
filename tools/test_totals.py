import unittest
from unittest.mock import patch
from totals import (DIR, Inventory, balance, compute, differences, entries, exceptional,
                    render, scored)
from totals_graph import load, verify


class Totals(unittest.TestCase):
    def test_marker_and_breaks(self):
        text = """@obverse
1. 1(u) 2(disz) udu
2. 5(disz) udu
@reverse
1. szunigin 1(u) 7(disz) udu
2. 1(disz) x"""
        self.assertEqual([r['disz'] for r in entries(text)],[2,5,7])
        for replacement in ('[5(disz)]','5(ban2)','5(disz) 1(disz)','5(disz)#'):
            self.assertFalse(entries(text.replace('5(disz)',replacement)))
        self.assertFalse(entries(text.replace('szunigin','other')))
        self.assertFalse(entries(text.replace('@reverse','@seal')))

    def test_signs(self):
        a=[('032','002'),('033','900')]
        b=[('900','004'),('032',)]
        self.assertTrue(balance(a,8,10,6))
        self.assertFalse(balance(b,8,10,6))
        self.assertEqual(differences(a),(-2,1,1))
        self.assertEqual(differences(b),(4,-2,1))
        self.assertEqual(differences(a[::-1]),differences(a))
        self.assertEqual([r['single'] for r in exceptional() if r['equal']],[1])
        with self.assertRaises(ValueError):
            differences([('899','899'),('003',)])

    def test_recompute(self):
        with patch('totals.Inventory',wraps=Inventory) as opening:
            tables=compute()
            opening.assert_called_once_with('development')
        for name,rows in tables.items():
            self.assertEqual(render(rows),(DIR/(name+'.csv')).read_bytes(),name)
        self.assertEqual(len(tables['controls']),33)
        self.assertEqual(len(tables['lines']),249)
        self.assertTrue(all(r['u_gesz2']=='10/60' for r in tables['recovery']))
        self.assertEqual(sorted((scored(tables['controls'],(x,y))
                                 for x in range(1,21) for y in range(1,121)),reverse=True)[:2],[24,16])
        self.assertEqual(sum(r['matches'] for r in tables['exchanges']),31)
        self.assertEqual(sum(r['alternates'] for r in tables['exchanges']),482)
        ratios={(r['first'],r['second']):r['ratio'] for r in tables['ratios']}
        self.assertEqual(ratios['H-904','M77 4520'],'4 7 1')
        self.assertEqual(ratios['H-904','H-930'],'1 2 0')
        self.assertEqual(ratios['H-904','M-511 M-512'],'3 5 1')
        self.assertFalse(any(r['balanced_curve'] for r in tables['scores']
                             if r['sample']=='other' and r['short']==8))
        frames={r['cisi']:r for r in tables['frames']}
        self.assertEqual(frames['M-331']['mirror'],frames['B-24']['segment'])
        self.assertEqual(frames['B-24']['complete'],'N')
        self.assertFalse(any(r['cisi']=='B-24' for r in tables['objects']))

    def test_release(self):
        verify(load())
