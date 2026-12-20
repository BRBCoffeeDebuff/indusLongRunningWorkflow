import unittest
from unittest.mock import patch
from grain import (DIR, compute, render, occurrences, opposite, tokens, lines, sensitivity,
                   broken_comparison, neighbours, Inventory)
from grain_graph import load,verify


class Grain(unittest.TestCase):
    def test_fragment_cannot_vote(self):
        data=[dict(sequence=t,complete=c,condition='Good',site_id='I19',carrier='SEAL:S')
              for t,c in [(']000-032-002-820+','N'),('+220-032-002-820-001+','Y'),
                          ('+220-032-002-820+','Y'),('+220-032-002-820+','Y'),
                          ('+000-220-032-002-820+','Y')]]
        rows=list(broken_comparison(data))
        self.assertEqual([r['use'] for r in rows],['no','no','yes','yes','no'])
        counts=next(sensitivity(rows))
        self.assertEqual((counts['fields'],counts['designs'],counts['fish']),(2,1,1))
        self.assertFalse(tokens(data[0]))

    def test_order_and_opposite(self):
        self.assertEqual(list(occurrences(('002','390','034','155'))),
                         [('390',0,'before'),('390',2,'after')])
        self.assertFalse(list(occurrences(('390','013'))))
        self.assertEqual(opposite(('032','700')),2)
        self.assertIsNone(opposite(('700','002')))
        self.assertIsNone(opposite(('700','032','390')))

    def test_leave_out(self):
        r=dict(cisi='H-2186',field='519.2',complete='Y',sequence='+390-004-155-390+')
        self.assertTrue(all(t['fields']==0 for t in neighbours([r])))

    def test_numbered_atf(self):
        s=b"""&P123456
@obverse
1. 3(ban2) sze
2. 3(ban2) [sze]
3. 3(ban2) sze# gur
4. 2(ban2) sze [...]
5. 2(ban2) sze-ba
6. 22(disz) udu
@reverse
@column 1
2. 5(disz) udu
@seal 1
@column 2
1. 3(ban2) sze
"""
        self.assertEqual([(r['count'],r['rest']) for r in lines(s)],[(3,'sze'),(5,'udu')])

    def test_reproduce(self):
        with patch('grain.Inventory',wraps=Inventory) as source:
            tables=compute()
            source.assert_called_once_with('development')
        for name,rows in tables.items():
            self.assertEqual((DIR/(name+'.csv')).read_bytes(),render(rows),name)
        by_object={r['cisi']:r for r in tables['house']}
        self.assertEqual((len(by_object),len(tables['house'])),(11,17))
        self.assertEqual({r['room'] for r in tables['house'] if r['lot_item'].startswith('3064-')},{2,3})
        self.assertEqual({r['other_tall'] for r in tables['tablets']},{2,4,'unknown'})
        self.assertEqual(len({r['pid'] for r in tables['witnesses']}),12)
        self.assertEqual({r['site_id'] for r in tables['witnesses'] if r['next_word'] in ('kasz','sze')},{'N303380'})
        self.assertEqual(tables['sensitivity'][0]['fish'],5)

    def test_graph(self):
        db=load()
        try:
            verify(db)
            rows=db.execute("""SELECT p.properties FROM edges e JOIN nodes p ON e.dst=p.id
                WHERE e.src='kg:hypothesis:153:gap' AND e.kind='candidate_restoration'""")
            self.assertEqual(len(list(rows)),2)
        finally:
            db.close()
