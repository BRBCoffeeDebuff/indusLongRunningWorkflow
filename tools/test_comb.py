"""Tests for Study 118."""
from unittest import TestCase
import comb


class CombTests(TestCase):
    def test_shared_line_is_one_link(self):
        f={n:[{'cisi':str(n)}] for n in range(1,6)}
        q=('740','337')
        rows=[(q,1,'TAB'),(q,2,'SEAL'),(q,3,'TAB'),(('400',*q),4,'TAB'),
              (('400',*q,'484'),5,'TAB')]
        hits=list(comb.links(f,rows,'all','all','catalogue'))
        self.assertEqual(len(hits),1)
        self.assertEqual(hits[0][3:7],['400','740 337','ST','T'])

    def test_count_order_and_third_face(self):
        f={n:[{'cisi':str(n)}]*m for n,m in [(1829,2),(2,2),(3,3)]}
        q=('151','229')
        rows=[(q,1829,'TAB'),(('700','033'),1829,'TAB'),
              (('400',*q),2,'TAB'),(('033','700'),2,'TAB'),
              (('400',*q),3,'TAB'),(('700','033'),3,'TAB')]
        def flags(r):
            hits=list(comb.partners(f,r,'all','all','catalogue'))
            self.assertEqual(len(hits),1)
            return hits[0][7:10]
        self.assertEqual(flags(rows),[0,1,0])
        self.assertEqual(flags(comb.earlier_count(rows)),[0,0,0])
        self.assertEqual(rows[1][0],('700','033'))

    def test_neighbours_exclude_copies_and_discovery(self):
        f={n:[{'cisi':str(n)}] for n in [1,2,3,4,2887]}
        q=('845','140','740')
        target=('845','686','740')
        t=[(x,k,s,'SEAL','Fair') for x,k,s in
           [(q,1,'H'),(q,2,'H'),(target,2887,'M'),(('407',*q),3,'M')]]
        self.assertFalse(list(comb.masked(f,t[:3])))
        trial,=comb.masked(f,t)
        self.assertEqual(trial[0],'target')
        self.assertEqual(trial[6:10],['686','740','140',0])
        self.assertEqual(trial[-1],1)
        controls=list(comb.masked(f,t+[(('405',*q),4,'M','SEAL','Fine')]))
        self.assertEqual(len(controls),3)
        self.assertTrue(all(r[0]=='control' and r[9]==1 for r in controls))

    def test_alternative_does_not_change_fair_pool(self):
        f={1693:[dict(cisi='H-802',text='+400-740-337-000+',condition='Poor',site='Harappa')]}
        a=list(comb.alternative([],f))
        self.assertEqual(a[0][0][-1],'484')
        self.assertFalse(comb.selection(a,'all','fair_plus'))
        self.assertTrue(f[1693][0]['text'].endswith('000+'))

    def test_matches_are_by_second_and_length(self):
        rows=[(('400','740','337'),1,'TAB'),(('400','740','337'),2,'TAB'),
              (('001','740','100'),3,'SEAL'),(('001','020','100'),4,'SEAL')]
        results=list(comb.matched(rows,'Harappa','all'))
        totals={t:sum(r[-2] for r in results if r[2]==t)
                for t in ['length','length_second','omit_337']}
        self.assertEqual(totals,{'length':2,'length_second':1,'omit_337':0})
