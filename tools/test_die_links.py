"""Geometric checks and field boundaries for Study 133."""
import random
import unittest
from collections import Counter

import die_links as dl


class Landmarks(unittest.TestCase):
    def test_animal_does_not_affect_registration(self):
        points = {'a': 0j, 'b': 1j, 'c': 1, 'horn': 9}
        transformed = {k: v*2j+3 for k, v in points.items()}
        transformed['horn'] += 4
        ratio, residual, err = dl.project((points, .5), (transformed, .25), 'abc')
        self.assertAlmostEqual(ratio, 1)
        self.assertAlmostEqual(residual, 0)
        self.assertAlmostEqual(err['horn'], 1)
        ratio, residual, _ = dl.project((points, 1), (transformed, 1), 'abc', True)
        self.assertAlmostEqual(ratio, 1)
        self.assertGreater(residual, 0)

    def test_reflection_does_not_fit(self):
        a = {'a': 2j, 'b': 1, 'c': 0j}
        b = {k: v.conjugate() for k, v in a.items()}
        _, residual, _ = dl.project((a, 1), (b, 1), 'abc')
        self.assertGreater(residual, 0)

    def test_only_common_points_enter_rank(self):
        a = {'top': 0, 'left': 1, 'right': 2, 'horn': 1j, 'rear': 2j}
        b = dict(a, right=20, horn=20j)
        c = {'top': 0, 'left': 1, 'rear': 3j}
        data = dict(a=(a, 1), b=(b, 1), c=(c, 1))
        self.assertEqual(dl.rank(data, 'a', ['b', 'c']), [('b', 0, 0), ('c', 0, 1)])

    def test_perturbation_in_physical_units(self):
        a = {str(i): 4+1j*i for i in range(20)}
        b, u = dl.jiggle((a, .05), .25, random.Random(0))
        self.assertTrue(all(0 < abs(a[k]-b[k])*u <= .25 for k in a))


class Restoration(unittest.TestCase):
    def test_exclude_pot_duplicates_and_longer_texts(self):
        def line(s, k, medium='SEAL', grade='Good'):
            return tuple(s), k, 'site', medium, grade
        data = [line('abcd', 1938, 'TAG'), line('abcd', 1), line('abcd', 2),
                line('abcd', 3, 'TAB'), line('abcd', 4, 'TAB'), line('xbcd', 5, 'TAB'),
                line('zabc', 6, 'TAG'), line('yzabc', 7), line('efgh', 8, 'TAB'),
                line('efgh', 9), line('tfgh', 1387, grade='Poor')]
        results = list(dl.recover(data))
        self.assertEqual(Counter(r[5] for r in results), Counter(hit=1, miss=1, tie=1, **{'no example': 1}))
        self.assertEqual(results[0][3], '3 4')
        for settings in [dict(quality=True), dict(stamps=True)]:
            self.assertEqual(sum(r[5] == 'hit' for r in dl.recover(data, **settings)), 2)
