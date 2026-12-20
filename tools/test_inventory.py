"""Coverage, audit, retrieval and partition isolation for Study 152."""
from collections import defaultdict
from copy import deepcopy
import gzip
import unittest

from inventory_access import Inventory, select_editions, ATF
from hashlib import sha256
from inventory_graph import DIR, check, evidence_check, read, SPLITS
from inventory_register import export_bytes


class TestInventory(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sites,cls.rows = check()

    def test_text_boundaries(self):
        content = b'&P000001 = A\n1. row\n& blank space \n&Q001000 = unrelated\n& P000002 = other group\n&P000001 = copy\n'
        self.assertEqual(list(select_editions({'P000001'},content)),[
            ('P000001',b'&P000001 = A\n1. row\n& blank space \n'), ('P000001',b'&P000001 = copy\n')])

    def test_cached_text_membership(self):
        seen = set()
        for group in SPLITS:
            with gzip.open(DIR/(group+'.atf.gz')) as f:
                text = f.read()
            self.assertEqual(sha256(text).hexdigest(),ATF[group])
            expected = {f'P{pid:06d}' for sid,p in self.rows.items() if self.sites[sid]['split']==group
                        for r in p.get('cdli',[]) if r[6]!='unindexed' for pid in r[-1]}
            import re
            keys = re.findall(r'(?m)^&[ \t]*([A-Za-z][0-9]+)\b',text.decode('utf8'))
            self.assertEqual(set(keys),expected)
            self.assertFalse(seen.intersection(keys))
            seen.update(keys)

    def test_membership(self):
        self.assertEqual(332,len(self.sites))
        self.assertEqual([232,100],[sum(r['split']==s for r in self.sites.values()) for s in SPLITS])
        self.assertTrue(all(len({v['split'] for v in self.sites.values() if v['block']==r['block']})==1
                            for r in self.sites.values()))

    def test_exact_sources(self):
        c = read('coverage')
        for k,total in dict(cdli_ids=168046,cdli_atf=54908,cdli_with_lines=53750,
                            indus_fields=5314,indus_objects=4340,museum_records=2596,
                            samples=3142,plant_rows=93,egypt_entries=40,atlas_entries=10,
                            cdli_excavation_numbers=34822,reports=32).items():
            self.assertEqual(total,sum(int(r[k]) for r in c),k)
        self.assertTrue(all(r['disagreements']=='unassessed' and 'absent' not in r.values() for r in c))

    def test_reject_cross_site(self):
        altered = deepcopy(self.rows)
        altered['E01']['indus'] = [altered['I19']['indus'].pop()]
        with self.assertRaises(ValueError):
            evidence_check(self.sites,altered)
        with self.assertRaises(ValueError):
            Inventory('both')

    def test_reject_repeated_object(self):
        altered = deepcopy(self.rows)
        pids = altered['N3305']['cdli'][0][-1]
        pids.append(pids[0])
        with self.assertRaises(ValueError):
            evidence_check(self.sites,altered)

    def test_snapshot_round_trip(self):
        for split in SPLITS:
            inv = Inventory(split)
            payload = defaultdict(lambda:defaultdict(list))
            expected = {s for s,r in self.sites.items() if r['split']==split}
            self.assertEqual(expected,set(inv.sites))
            for sid,parts in inv.data.items():
                for key,p in sorted(parts.items(),key=lambda x:x[1]['ordinal']):
                    self.assertEqual(split,p['split'])
                    self.assertTrue(inv.references[key])
                    payload[sid][p['collection']].extend(p['records'])
            self.assertEqual(gzip.decompress(export_bytes(payload,self.sites,split)),
                             gzip.decompress((DIR/(split+'.jsonl.gz')).read_bytes()))

    def test_default_data_and_queries(self):
        db = Inventory()
        self.assertEqual(0,db.records('E01')['total'])
        self.assertEqual(232,db.sites_page()['total'])
        self.assertEqual(1,db.records('N3305','cdli','P000001')['total'])
        self.assertGreater(db.records('N3305','cdli','Raum',True)['total'],0)
        self.assertGreater(db.records('I19','indus')['total'],1900)
        self.assertEqual(0,db.records('I19','indus',room_only=True)['total'])
        self.assertTrue(all(row['record']['url'].startswith('https://cdli.earth/P')
                            for row in db.records('N3305','cdli',offset=12)['results']))

    def test_reserved_data(self):
        db = Inventory('holdout')
        self.assertEqual(0,db.records('N3305')['total'])
        self.assertEqual(100,db.sites_page()['total'])
        for name,col in [('met','museum_records'),('cdli','cdli_ids'),('dates','samples')]:
            for k,v in db.sites.items():
                self.assertEqual(int(v[col]),db.records(k,name)['total'])
