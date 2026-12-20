"""Audit context boundaries, normalization and public search vocabulary."""
from collections import Counter
import json
import unittest

import context_evidence as ce
import graph_schema as gs
from knowledge_graph import load


class ContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = load()

    @classmethod
    def tearDownClass(cls):
        cls.db.close()

    def test_provenance(self):
        ce.verify(self.db)
        obs = {r['id']: r for r in ce.rows('observations')}
        self.assertEqual(len(obs), 41)
        self.assertEqual(len({r['case'] for r in obs.values()}), 7)
        for r in obs.values():
            self.assertTrue(all(r[f] for f in ('basis', 'limit', 'refs', 'time_link', 'scope')))
        cited = set(r['id'] for r in ce.rows('sources'))
        for name in ('cases', 'units', 'witnesses', 'observations'):
            for r in ce.rows(name):
                self.assertLessEqual(set(r['refs'].split()), cited)

    def test_comparisons(self):
        def neighbors(uid, relation):
            return {r[0] for r in self.db.execute(
                'SELECT dst FROM edges WHERE src=? AND kind=?', (uid, relation))}
        self.assertFalse(neighbors('kg:witness:UET', 'reported_find_unit'))
        self.assertEqual(neighbors('kg:witness:MET', 'reported_find_unit'), {'kg:unit:516B'})
        self.assertEqual(neighbors('kg:witness:EB', 'reported_find_unit'), {'kg:unit:L2712'})
        self.assertEqual(neighbors('kg:evidence:146:e4', 'observation_unit'), {'kg:unit:L2617'})
        self.assertEqual(neighbors('kg:witness:L193', 'field_record'), {'kg:record:2115'})
        self.assertNotIn('kg:topic:bread', neighbors('kg:evidence:146:k4', 'indexed_topic'))
        self.assertNotIn('kg:topic:sealing', neighbors('kg:evidence:146:p3', 'indexed_topic'))
        barley = [r for r in ce.rows('observations') if 'barley' in r['terms'].split()]
        self.assertEqual(Counter(r['basis'] for r in barley), {'text': 3, 'offering': 1})

    def test_lexicon(self):
        refs = {r['id']: r for r in ce.rows('sources')}
        glosses = list(ce.rows('lexicon'))
        self.assertEqual(Counter(refs[g['source']]['lang'] for g in glosses),
                         dict(gu=2, tr=4, ar=6, fa=4, he=2))
        for gloss in glosses:
            uid = 'kg:evidence:146:' + gloss['observation']
            props, = self.db.execute('SELECT properties FROM nodes WHERE id=?', (uid,)).fetchone()
            self.assertIn(gloss['expression'], {g['expression'] for g in json.loads(props)['glosses']})

    def test_clay_count(self):
        pieces = list(ce.rows('closures'))
        self.assertEqual(len({r['field'].lstrip('0') for r in pieces}), 15)
        self.assertEqual(sum(int(r['impressions']) > 1 for r in pieces), 9)
        self.assertEqual(sum(r['narrow_area'] == 'W' for r in pieces), 10)
        self.assertEqual(Counter(r['contact'] for r in pieces if 'D6' in r['families'].split()),
                         dict(structure=3, jar=1))

    def test_registry(self):
        gs.coverage(self.db)
        mapped = {(r, s, d): (k, m) for r, s, d, k, m in gs.vocabulary()['links']}
        self.assertEqual(mapped['catalogued_as', 'object', 'record'], ('catalogued_as', 'recorded'))
        self.assertEqual(mapped['catalogued_as', 'record', 'observation'], ('annotation', 'reported'))
        self.assertEqual(mapped['visual_candidate', 'sign', 'sign'], ('resemblance', 'comparison'))
        self.db.execute('SAVEPOINT probe')
        try:
            self.db.execute("INSERT INTO edges VALUES ('kg:case:ur','site:Ur','catalogued_as','{}')")
            with self.assertRaisesRegex(ValueError, 'Unmapped relations'):
                gs.coverage(self.db)
        finally:
            self.db.execute('ROLLBACK TO probe')
            self.db.execute('RELEASE probe')


if __name__ == '__main__':
    unittest.main()
