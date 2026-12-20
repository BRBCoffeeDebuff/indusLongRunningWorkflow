import csv
import unittest

from evidence_search import Search, corpus, fuse
from search_pilot import DIR, questions, pilot_docs


class SearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.search=Search(corpus())

    def test_scope(self):
        docs=self.search.docs
        self.assertGreaterEqual(len(docs),446)
        self.assertEqual(len({r['site_id'] for r in docs.values()}),232)
        self.assertEqual(self.search.lookup('seal',site_id='E01')['results'],[])
        for row in docs.values():
            self.assertTrue(row['citations'])
            self.assertTrue(all(c['url'] for c in row['citations']))
            for uid in row['comparisons']+row['premises']:
                self.assertEqual(docs[uid]['site_id'],row['site_id'])

    def test_correction(self):
        s=self.search
        self.assertEqual(s.docs['kg:reading:153:ledger']['premises'],['kg:evidence:153:P315709'])
        self.assertEqual(len(s.lookup('P315709',site_id='N303380',exact=True)['results']),2)
        self.assertFalse(s.lookup('P315709',site_id='I19',exact=True)['results'])

    def test_identifier(self):
        s=self.search
        self.assertEqual(len(s.lookup('h-2186',exact=True)['results']),3)
        self.assertFalse(s.lookup('H-218',exact=True)['results'])
        self.assertFalse(s.lookup('H-2186',site_id='N5701',exact=True)['results'])
        with self.assertRaises(ValueError):
            s.lookup(' ')

    def test_alternate_reading(self):
        hits=self.search.lookup('H-930',site_id='I19',exact=True)['results']
        self.assertEqual({r['id'] for r in hits},{'kg:evidence:154:H-930','kg:reading:154:alternative'})
        self.assertEqual(self.search.docs['kg:reading:154:alternative']['premises'],['kg:evidence:154:H-930'])
        self.assertEqual(self.search.docs['kg:evidence:154:P137936']['site_id'],'N1167')
        self.assertFalse(self.search.lookup('P137936',site_id='I19',exact=True)['results'])

    def test_competing_counts(self):
        ranks=self.search.lookup('L-193',expand=True)['results']
        self.assertTrue({'kg:evidence:151:a02','kg:evidence:151:a03'}<={d['id'] for d in ranks})
        self.assertEqual(fuse(['x','y'],['y','z'])[0],'y')

    def test_saved_ranks(self):
        s=Search(pilot_docs())
        self.assertEqual(len(s.docs),393)
        with (DIR/'ranks.csv').open(encoding='utf8') as f:
            results={(r['id'],r['language'],r['method']):r for r in csv.DictReader(f)}
        self.assertEqual(len(results),144)
        for qid,lang,q,required in questions():
            lexical=s.rank(q)['lexical']
            for method in ('lexical','dense','hybrid','lexical_graph','dense_graph','hybrid_graph'):
                row=results[qid,lang,method]
                hits=row['top5'].split()
                self.assertEqual(len(set(hits)),len(hits))
                self.assertTrue(set(hits)<=s.docs.keys())
                self.assertEqual(int(row['found']),len(required.intersection(hits)))
                self.assertEqual(int(row['all5']),int(required.issubset(hits)))
                if method=='lexical':
                    self.assertEqual(lexical[:5],hits)
                elif method=='lexical_graph':
                    self.assertEqual(list(s.expand(lexical))[:5],hits)
