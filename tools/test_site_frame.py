"""Study 150. Check separation, identity, sample joins and the production export."""
import json
import unittest
from collections import Counter,defaultdict

import site_comparison as study
from site_frame import read, groups, OLD
from site_pack import pack
from site_graph import proposed, load


class SiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sites=study.checked_sites()
        cls.dates=read('dates')

    def test_blocks(self):
        partitions=defaultdict(set)
        for sid,s in self.sites.items():
            partitions[s['block']].add(s['split'])
            if s['split']=='holdout':
                self.assertNotIn(sid,OLD)
                self.assertFalse(s['prior_site'])
        self.assertTrue(all(len(v)==1 for v in partitions.values()))
        self.assertEqual(len(partitions),234)
        self.assertEqual(sum('holdout' in v for v in partitions.values()),75)

    def test_transitive_proximity(self):
        frame=[dict(site_id=k,region='Iraq',position=(32+x,44)) for k,x in
               [('A',0),('B',.07),('C',.14),('D',1)]]
        self.assertEqual(groups(frame),dict(A='A',B='A',C='A',D='D'))

    def test_sources_and_aliases(self):
        rows=self.dates+read('plants')+read('egypt')
        self.assertEqual(set(self.sites),{r['site_id'] for r in rows})
        for row in rows:
            if 'split' in row:
                self.assertEqual(row['split'],self.sites[row['site_id']]['split'])
        for key in ('DateID','LabID'):
            self.assertEqual(len(set(r[key] for r in self.dates)),3142)
        shared=defaultdict(set)
        for r in self.dates:
            shared[r['SiteID']].add(r['site_id'])
        self.assertTrue(all(len(v)==1 for v in shared.values()))
        self.assertEqual(shared['12947'],shared['4949'])
        self.assertEqual(self.sites['N1724']['region'],'Syria')
        self.assertEqual({r['Country'] for r in self.dates if r['SiteID']=='1724'},{'IL','SY'})

    def test_development_only(self):
        for t in ('storage','notes','inscriptions','atlas','cuneiform'):
            self.assertTrue(list(study.develop(self.sites,t)))
        for name,run in [('storage',study.storage),('coverage',study.coverage),('inscriptions',study.inscriptions)]:
            self.assertEqual([{k:str(v) for k,v in r.items()} for r in run(self.sites)],read(name))
        t=list(study.storage(self.sites))
        self.assertEqual((len(t),sum(bool(r['grain_rows']) for r in t),sum(bool(r['same_row']) for r in t)),(6,3,2))
        stone=next(r for r in self.dates if r['DateID']=='9361')
        self.assertIn('grain storage',stone['SiteContext'])
        self.assertFalse(study.GRAIN.search(stone['Material']+' '+stone['Species']))

    def test_graph(self):
        from site_graph import verify
        db=load()
        try:
            verify(db)
        finally:
            db.close()
        n,e=proposed()
        held={i for i,k,p in n if json.loads(p).get('split')=='holdout'}
        self.assertEqual(len(held),300)
        self.assertFalse(any(a in held and k in ('indexed_topic','case_document','compare_accounts')
                             for a,b,k,p in e))
        self.assertEqual(Counter(k for i,k,p in n if i in held),
                         {'site':100,'archaeological_case':100,'context_observation':100})

    def test_archive(self):
        pack()
