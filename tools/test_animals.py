import csv
import unittest
from collections import Counter, defaultdict
from pathlib import Path

from animals import OUT, counts, field137, inspect, matched
from boundaries import read
from weights import objects


class AnimalTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fields, _, texts = read(Path(__file__).resolve().parents[1] / 'data')
        indexed = defaultdict(list)
        for q, k, *_ in texts:
            indexed[k].append(q)
        cls.rows = list(objects(cls.fields, indexed))
        with (OUT / 'observations.csv').open() as fp:
            cls.notes = list(csv.DictReader(fp))
        cls.audit = list(inspect(cls.rows, cls.fields, cls.notes))

    def test_coverage(self):
        self.assertEqual(Counter(r[8] for r in self.rows), {1: 1, 2: 82, 3: 117, 4: 87, 6: 2})
        self.assertEqual(Counter(r['assessment'] for r in self.audit),
                         dict(clear=6, tentative=1, pattern=9, repeat=1, unseen=28))
        self.assertTrue(all(not r['bodies'] and r['equal'] == '' for r in self.audit
                            if r['assessment'] in ('pattern', 'unseen', 'repeat')))
        self.assertNotIn('H-977', [r['cisi'] for r in self.audit])
        with (OUT / 'sources.csv').open() as fp:
            sources = {x['id'] for x in csv.DictReader(fp)}
        self.assertFalse({x['source'] for x in self.notes} - sources)

    def test_key_and_photo(self):
        for extra in (self.notes[0], dict(self.notes[0], key='99999')):
            with self.assertRaises(ValueError):
                list(inspect(self.rows, self.fields, self.notes + [extra]))
        with self.assertRaises(ValueError):
            list(inspect(self.rows, self.fields, [dict(self.notes[0], cisi='H-350')]))

    def test_designs(self):
        designs = list(counts(self.audit))
        self.assertEqual(Counter(r[0] for r in designs),
                         dict(clear=5, fair_intact=5, include_tentative=6))
        for run in ('clear', 'fair_intact', 'include_tentative'):
            fish = [r for r in designs if r[0] == run and r[1] == 'fish']
            self.assertEqual(sorted(r[4] for r in fish), [2, 3, 4])
            self.assertTrue(all(r[5:7] == ('1', 0) for r in fish))
        self.assertIn('H-849 H-850', [r[-1] for r in designs if r[0] == 'clear'])

    def test_exact_lines(self):
        pairs = list(matched(self.rows, self.fields))
        self.assertEqual(len({p[0] for p in pairs}), 6)
        self.assertEqual(Counter(p[-2] for p in pairs), {-1: 3, 0: 1, 1: 2, -2: 1})
        self.assertTrue(all(p[4] != p[8] for p in pairs))
        self.assertEqual(sorted(p[-2] for p in pairs if p[-1]), [-2, -1, -1, 1, 1])

    def test_complete_pair_versus_one_sign(self):
        rows = list(field137(self.fields))
        self.assertEqual(len(rows), 16)
        self.assertEqual({r[0] for r in rows if r[-2]}, {392, 598, 644, 830, 1246, 1853, 5396})
        self.assertEqual({r[1] for r in rows if r[-2]}, {'Harappa'})
