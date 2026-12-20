"""Checks on Study 149, including held-out designs and conflicting editions."""
from collections import Counter
import unittest

from crescent import ROOT, learn, tables, render, figure


class CrescentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tables = list(tables(ROOT / 'data'))
        cls.results = {name: rows for name, _, rows in cls.tables}

    def test_exports(self):
        path, data = figure(self.tables[0])
        self.assertEqual(data, path.read_bytes())
        for table in self.tables:
            path, data = render(table)
            self.assertEqual(data, path.read_bytes())

    def test_constants_and_ties(self):
        rows = [dict(mode=m, ratio=n) for m, n in [('sign', 1), ('image', 2)]]
        self.assertEqual(learn(rows), 1)
        self.assertGreater(learn(rows[1:]), 2)

    def test_no_same_line_in_training(self):
        predictions = [p for p in self.results['predictions'] if p[0]=='all']
        self.assertEqual(len({p[2] for p in predictions}), 32)
        for p in predictions:
            expected = learn([dict(ratio=q[5], mode=q[6]) for q in predictions if q[1] != p[1]])
            self.assertEqual(p[8], expected)
        self.assertEqual([p[3] for p in predictions if p[6]!=p[9]], ['M-604'])
        self.assertEqual(self.results['scores'][0][2:], (3,32,10,22,31,31,31,31))
        self.assertFalse({r[2] for r in self.results['outside']} & {p[1] for p in predictions})
        self.assertEqual(Counter((r[3]==7,r[-1]) for r in self.results['outside']),
                         {(True,1):10, (False,1):79, (False,0):7})

    def test_alternate_does_not_replace_measurements(self):
        p = self.results['predictions']
        values = {r[0]:r[5] for r in p if r[3]=='M-604'}
        self.assertAlmostEqual(values['all'], 34.3/26.2)
        self.assertAlmostEqual(values['alternate'], 1.3/.6)
        self.assertNotIn('strict', values)

    def test_no_transfer_of_exact_motifs(self):
        pairs = [r for r in self.results['transfer'] if r[4]]
        self.assertEqual(Counter(r[:2] for r in pairs),
                         {('all','777'):2, ('mackay','777'):2, ('mackay','782'):2})
        self.assertTrue(all(not r[-1] for r in pairs))

    def test_damaged_and_multiline(self):
        rows = [r for r in self.results['occurrences'] if r[0]=='923']
        self.assertEqual(len(rows),45)
        self.assertEqual([r[8] for r in rows if r[3]=='M-531'], ['+000-923-000+'])
        self.assertEqual([r[3] for r in rows if r[7]=='Elep' and r[6].startswith('SEAL')], ['M-1153'])
        self.assertEqual([r[-1] for r in self.results['additions']], ['3044','3044','3782','3782'])
