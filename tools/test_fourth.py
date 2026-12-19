"""Tests for the rod and cross-site comparisons in Study 136."""
import unittest

from fourth import compare, depths, edges, ends, rod_scores, rules


def example(a, b, site='Kalibangan', medium='SEAL', quality='Fair'):
    return dict(first=a, second=b, total=int(b[-1]), site=site, grade=quality, medium=medium,
                layout={'0': 'short', '1': 'stacked', '3': 'tall'}[b[1]])


class Fourth(unittest.TestCase):
    def test_no_assumption_of_order_or_zero(self):
        self.assertEqual(ends([2, 4, 3]), [1, 5])
        self.assertEqual(ends([3, 1, 2]), [4])
        self.assertEqual(ends([2, 2, 3]), [])
        self.assertEqual(ends([6, 8, 9]), [7])
        self.assertEqual(ends([6, 8, 12]), [])

    def test_print_outlines_do_not_count(self):
        self.assertEqual(rules([255, 0, 0, 252, 0, 111, 255, 4, 255], 128), 1)
        with self.assertRaises(ValueError):
            rules([255, 255, 255], 128)

    def test_three_pip_faces_only(self):
        for t in (64, 128, 192):
            eligible = [r for r in rod_scores() if r[4] == t and r[3] == '4']
            self.assertEqual(sorted(r[6] for r in eligible), [2, 4, 4, 4, 6])
            self.assertEqual(sum(r[-2] for r in eligible), 3)
            self.assertEqual(sum(r[-1] for r in eligible), 0)

    def test_site_separation_and_quality(self):
        obs = example('390', '005')
        rows = [obs, obs, example('390', '004', 'Harappa'), example('390', '003', quality='Poor'),
                example('390', '035', 'Harappa', 'TAB', 'Poor'), example('390', '016')]
        self.assertEqual(compare(rows, 'exact', 'all'), ({'390': {'005'}}, {'390': {'035'}}))
        self.assertEqual(compare(rows, 'height', 'all'), ({'390': {5}}, {'390': {5}}))
        self.assertEqual(compare(rows, 'stacked', 'fair'), ({'390': {5, 6}}, {}))
        self.assertEqual(compare(rows, 'height', 'fair', 'Kalibangan'), ({}, {}))

    def test_family_is_optional(self):
        rows = [example(k, '005') for k in ('390', '405', '407')]
        self.assertEqual(len(compare(rows, 'height', 'all')[0]), 3)
        self.assertEqual(compare(rows, 'pooled', 'all')[0], {'fork': {5}})

    def test_links_preserve_fork_and_height(self):
        a = dict(example('390', '035', 'Harappa', 'TAB', 'Poor'), key=232, cisi='H-1355')
        b = dict(example('390', '005', 'Mohenjo-daro'), key=2472, cisi='M-1983')
        c = dict(example('405', '005'), key=1894, cisi='K-19')
        rows = list(edges([a, a, b, c, dict(b, site='Harappa')]))
        self.assertEqual([(r[3], *r[9:12]) for r in rows],
                         [('K-19', 0, 0, 0), ('M-1983', 1, 0, 0)])
        self.assertTrue(all(r[-1].startswith('https://') for r in rows))

    def test_both_depths_retained(self):
        bars = list(depths())
        self.assertEqual(len(bars), 22)
        self.assertTrue(all(r[-2] for r in bars))
        self.assertEqual([(r[4], r[-1]) for r in bars if r[1] == '12'], [(9, 1), (70, 0)])
