"""Checks for Study 115."""
from collections import Counter
from itertools import combinations
from unittest import TestCase

import hoard


class HoardTests(TestCase):
    def test_ending(self):
        for text in (']000-001-820+', '+001-820+'):
            self.assertEqual(hoard.terminal(dict(text=text)), hoard.WHEEL)
        for text in (']000-820+', '+001-820[', '+001/820+', '+001-999+'):
            self.assertEqual(hoard.terminal(dict(text=text)), ())

    def test_seal_draws(self):
        labels = ['a','b','a','x','b','x','x','','']
        for n in (2,4,6):
            for cap in (2,None):
                expected = sum(any(k and v>1 and (not cap or labels.count(k)<=cap)
                                   for k,v in Counter(sub).items()) for sub in combinations(labels,n))
                self.assertEqual(hoard.repeats(Counter(labels),n,cap), expected)

    def test_pair_filter(self):
        r = dict(text='+520-220-415+',site='Harappa',type='TAB:I',complete='Y')
        t = dict(r,text='+590-032-645-003+')
        self.assertEqual(hoard.full_pair([t,r]), hoard.full_pair([r,t]))
        self.assertIsNotNone(hoard.full_pair([r,t]))
        for other in (dict(t,text='+590-000+'),dict(t,text='+590/032+'),dict(t,complete='?')):
            self.assertIsNone(hoard.full_pair([r,other]))

    def test_mask_copies_and_new_designs(self):
        a = ('520','220','415')
        b = ('590','032','645','003')
        c = ('591','033','645','003')
        rows = {k:v for k,*v in hoard.test_masks({1:(a,b),2:(a,b),3:(a,c)},1)}
        # Each of three records admits both orientations. The rare variant
        # retrieves the frequent design, but one hidden neighbour differs.
        self.assertEqual(rows['object'],[6,5,3,2,3,2])
        self.assertEqual(rows['object_require_two'],[6,3,1,0,1,0])
        self.assertEqual(rows['design'],[6,3,3,0,3,0])

    def test_faces_are_not_reversed(self):
        q = ('520','220','415')
        r = ('590','032','645','003')
        self.assertEqual(hoard.predict(hoard.eligible({1:(q,r)},2),2),
                         {('415','032'), ('645','520')})
        self.assertEqual(len(list(hoard.eligible({1:(q,q)},2))), 1)
