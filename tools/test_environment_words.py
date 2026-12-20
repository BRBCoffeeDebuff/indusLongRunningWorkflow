from itertools import combinations
import unittest
from unittest.mock import patch

import environment_words as study
import environment_graph as graph


class EnvironmentTests(unittest.TestCase):
    def test_distribution(self):
        for n in range(7):
            for k in range(n+1):
                for d in range(n+1):
                    draws=list(combinations(range(n),d))
                    hits=[sum(x<k for x in r) for r in draws]
                    expected=[hits.count(i)/len(draws) for i in range(d+1)]
                    self.assertEqual(study.hyper(n,k,d),expected)
                    self.assertAlmostEqual(study.probability(n,k,d),1-expected[0])
        self.assertEqual(study.contact({1},{0},3),(1,1))
        self.assertEqual(study.contact({1,2},{0},5)[0],1)
        self.assertEqual(study.contact({0,1},set(),2),(0,0))
        self.assertAlmostEqual(study.tails([.1,.4,.5],0),.2)
        with self.assertRaises(ValueError):
            study.contact({0},{0},2)

    def test_direction(self):
        rows=[('x','one',4,{0,2},{1,3})]
        q=study.proxy('word',rows)
        self.assertEqual([q[x] for x in ('with_term','before','after','touch')],[1,1,1,1])
        data={('x','SEAL',('220','002','240')),('y','TAB',('002','220','003'))}
        def run(d):
            return study.statistics('test',d,{'220','240'},{'002','003'},'test')
        self.assertEqual(run(data),run({(s,m,t[::-1]) for s,m,t in data}))
        self.assertEqual(run(data)[0][0]['free_expected'],1)

    def test_knossos(self):
        data=b'location;identifier;original\nKN;1;OVISm 1 OVISf 2\nKN;1;OVISm 1 OVISf 2\nKN;2;OVISf [3]\nKN;3;OVISm 5\nKN;3;OVISm 4\nKN;4;\nPY;5;OVISm 7\n'
        with patch.object(study.Path,'read_bytes',return_value=data):
            with self.assertRaises(ValueError):
                study.knossos('fixture')
            with patch.object(study,'LB_HASH',study.hashlib.sha256(data).hexdigest()):
                result=study.knossos('fixture')
        female=result['linearb'][1]
        self.assertEqual([female[x] for x in ('distinct_ids','conflicting','all_rows','before','after')],[4,1,2,1,1])

    def test_regenerate(self):
        with patch.object(study,'knossos',return_value={}), patch.object(
                study,'Inventory',wraps=study.Inventory) as opening:
            tables=study.compute(study.load())
            opening.assert_called_once_with('development')
        for name,rows in tables.items():
            self.assertEqual(study.output(rows),(study.DIR/(name+'.csv')).read_bytes(),name)
        self.assertEqual(sum(len(r['keys'].split()) for r in tables['catalog']),2200)
        self.assertEqual(len(tables['catalog']),1514)
        self.assertEqual(len(tables['harappa']),1921)
        self.assertEqual(len([r for r in tables['harappa'] if r['area']=='ABTrench 42']),1)
        self.assertEqual(sum(r['fields'] for r in tables['harappa']),2717)
        predictions=[r for r in tables['predictions'] if r['sample']=='catalog']
        self.assertEqual(len({r['canonical'] for r in predictions}),51)
        common=[r for r in predictions if '-' not in [r['outer_prediction'],r['fish_prediction']]]
        self.assertEqual(len(common),38)
        self.assertEqual(sum(r['mark']==r['outer_prediction'] for r in common),34)
        self.assertEqual(sum(r['mark']==r['fish_prediction'] for r in common),32)
        for r in predictions:
            other=[q for q in predictions if q['site_id']!=r['site_id'] and q['code']==r['code']]
            self.assertEqual(sum(q['mark']=='002' for q in other),r['fish_short'])
        self.assertEqual(tables['sumerian'][0]['contributing'],347)
        self.assertFalse(any(r['components'] for r in tables['paired']))

    def test_external_rows_do_not_enter_site_search(self):
        from evidence_search import passages
        db=study.load()
        graph.verify(db)
        citations={r['id'] for r in graph.read('sources')}
        self.assertTrue(all(set(r['sources'].split())<=citations for r in graph.read('environment')))
        docs={r['id']:r for r in passages(db)}
        self.assertNotIn('kg:evidence:155:skull',docs)
        self.assertIn('kg:evidence:155:barley',docs['kg:evidence:155:H-1986']['comparisons'])
        self.assertEqual(docs['kg:reading:155:collective']['premises'],['kg:evidence:155:civic'])


if __name__=='__main__':
    unittest.main()
