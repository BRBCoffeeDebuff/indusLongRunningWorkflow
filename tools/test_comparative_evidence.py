import copy
import hashlib
import unittest

from comparative_evidence import (DIR, DOMAINS, checked_sites, check_tables, read, screen,
                                  profiles, validate)
from evidence_benchmark import trials


class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sites = checked_sites()
        cls.data = (read('records'), read('comparisons'), read('criteria'))

    def reject(self, group, n, **changes):
        inputs = copy.deepcopy(self.data)
        inputs[group][n].update(changes)
        with self.assertRaises(ValueError):
            validate(*inputs,self.sites)

    def test_scope(self):
        self.reject(0,0,site_id=next(k for k,v in self.sites.items() if v['split']=='holdout'))
        self.reject(0,0,locus='')
        self.reject(0,0,refs='missing')
        self.reject(0,0,domains='disagreements')
        self.reject(0,0,role='hypothesis')
        self.reject(0,0,role='evaluation')
        self.reject(0,0,id='a02')
        self.reject(0,0,scope='negative')

    def test_interpretations(self):
        self.reject(0,3,premises='')
        self.reject(0,3,premises='b06')
        self.reject(0,3,premises='a04')
        self.reject(0,3,role='observation')
        self.reject(1,0,second='a07')
        self.reject(2,0,standard='a05')
        self.reject(2,1,administrative_text='b04')
        self.reject(2,2,transaction='c01')

    def test_no_absence(self):
        records = validate(*self.data,self.sites)
        cells = list(profiles(self.sites,records,self.data[1]))
        self.assertEqual(232,len(cells))
        self.assertTrue(all(len(r)==len(DOMAINS)+2 for r in cells))
        self.assertFalse(any('absent' in r.values() for r in cells))
        self.assertEqual(9,sum(r['coverage']=='targeted' for r in cells))
        self.assertEqual(1,sum(r['disagreements']=='conflict' for r in cells))

    def test_screen(self):
        records = validate(*self.data,self.sites)
        rows = list(screen(records,self.data[2]))
        self.assertEqual([2,1,0],[sum(r[k] for r in rows) for k in ('site_lead','phase_lead','shared_unit')])
        self.assertTrue(all(r['commerce']=='unresolved' for r in rows))

    def test_pilot(self):
        for entry in (DIR/'pilot.sha256').read_text().splitlines():
            digest,name = entry.split()
            self.assertEqual(digest,hashlib.sha256((DIR/name).read_bytes()).hexdigest())
        self.assertEqual(72,len(list(trials())))
        check_tables()
