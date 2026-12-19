"""Checks for Study 116."""
from unittest import TestCase
from unittest.mock import patch

import strokes


def field(key, text, site='A', grade='Good'):
    return tuple(text.split()), key, site, 'TAB', grade


class StrokeTests(TestCase):
    def test_context(self):
        a = ('390','001','820')
        b = ('390','002','820')
        c = ('390','002','861')
        t = [(q, i, 'A', 'SEAL', 'Good')
             for i,q in enumerate([a,a,b,c,b+('240',)])]
        rows = list(strokes.distribution(t))
        self.assertEqual(rows[0], ['all','end','820',4,1,1,0,1,1])
        self.assertEqual(rows[3], ['all','any','820',4,1,2,0,1,1])

    def test_opposite_face_required(self):
        f = {j:[dict(cisi=str(j), condition='Good', site='A', type='TAB:I'),{}]
             for j in range(1,6)}
        t = [field(1,'869 060 001 820'), field(1,'400 740'),
             field(2,'400 740'), field(2,'869 060 820'),
             field(3,'740 400'), field(3,'869 060 820'),
             field(4,'869 060 820'), field(4,'400 740'),
             field(5,'869 060 820')]
        f[4].append({})
        rows = list(strokes.matched_tablets(t,f))
        self.assertEqual(len(rows),1)
        self.assertEqual(rows[0][-1],'2')

    def test_foreign_duplicate_is_removed(self):
        t = [field(1,'520 001 820'), field(2,'520 001 820','B'),
             field(3,'740 001 817','B'),field(4,'540 001 861','B'),
             field(5,'740 001 817','B'), field(6,'540 001 820','Unknown')]
        row = next(r for r in strokes.holdout(t) if r[2]=='A')
        self.assertEqual(row[4:], [1,2,'817 861','817 861',0,0])

    def test_ties_and_unseen_marker(self):
        t = [field(1,'520 001 820'),field(2,'740 002 817','B'),
             field(3,'540 002 820','B')]
        row = next(r for r in strokes.holdout(t) if r[2]=='A')
        self.assertEqual(row[6:], ['817 820','',0.5,0])

    def test_compatible_house_and_level(self):
        f = {1:[dict(cisi='test', type='SEAL:S', condition='Good', text='+001-820+')]}
        c = {1:dict(area='DK', section='G', block='3', house='II', room='4',
                    depth='-7.1', excavation='test')}
        w = [dict(block='3',room='4',house=h,level=l,dk=str(j))
             for j,(h,l) in enumerate([('III','-7.1'),('II','-8.1'),('','-6.0')])]
        with patch.object(strokes,'manual',return_value=w):
            self.assertEqual(next(strokes.dk(f,c))[9:], [1,0,1,1,'0 1 2','1'])

    def test_impressions_count_objects_once(self):
        records = strokes.manual('impressions')
        self.assertEqual(len({r['piece'] for r in records}),93)
        self.assertEqual(sum(int(r['impressions']) for r in records),133)
        rows = [(r['piece'],int(r['impressions']),r['stamp'],0,'',0,'') for r in records]
        stats = list(strokes.impression_test(rows))
        self.assertEqual(stats[0][2:],[93,62,25,6])
        self.assertIn(['same_stamp','D2',9,4,4,1],stats)

    def test_cross_medium_control(self):
        line = '740 690 435 255'
        t = [field(1,line),field(2,line,'B')]
        f = {1:[dict(text='+740-690-435-255+',cisi='H-1')],2:[dict(text='',cisi='H-2')]}
        for j,tail in enumerate(['002 861','240 235','240 235'],3):
            t.append((tuple((line+' '+tail).split()),j,'C','SEAL','Good'))
            f[j]=[dict(text='',cisi='M-'+str(j))]
        self.assertEqual(len(list(strokes.bridges(t,f))),12)
        counted = [r for r in strokes.cuts(t) if r[1]==6 and r[3]==2]
        self.assertEqual(len(counted),4)
        self.assertTrue(all(r[4:]==[1,1,1] for r in counted))
