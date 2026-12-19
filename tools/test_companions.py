"""Tests for Study 117."""
from unittest import TestCase
import companions as cp


class CompanionTests(TestCase):
    def test_no_match_through_damage_or_break(self):
        a = [('740','690','999','435','255')]
        self.assertEqual(cp.common(a,[cp.LINE]), ('435','255'))
        self.assertEqual(cp.common([cp.LINE[:2],cp.LINE[2:]],[cp.LINE]), ('435','255'))
        self.assertEqual(cp.common([('000','999')],[('000','999')]), ())

    def test_locations(self):
        a = cp.address(dict(area='DK',section='G south',block='2',house='IV',room='15',depth='-10.6'))
        self.assertTrue(cp.close(a,('DK','G','2','','15','-11.6')))
        for b in [('DK','G','2','V','15','-11.6'),('DK','G','2','IV','15','-11.7'),
                  ('DK','G','2','IV','15',''),('DK','G','2','IV','16','-10')]:
            self.assertFalse(cp.close(a,b))

    def test_control_sampling(self):
        f = {k:[dict(cisi=str(k),type='TAB:C' if k==1 else 'SEAL:S',
                     site='Mohenjo-daro',symbol='None',text='+001-002+')] for k in range(1,7)}
        c = {k:dict(area='DK',section='G',block='2',room=str(max(3,k)),depth='-8')
             for k in f}
        t = [(('001','002' if k<=4 else '003'),k,'Mohenjo-daro','','Fair') for k in f]
        _,pairs,stats,_ = cp.room_test(f,c,t)
        self.assertEqual(len(pairs),2)
        self.assertEqual(stats[0][5:9],[2,2,3,1])
        self.assertAlmostEqual(stats[0][9],2/3)

    def test_exclude_copies_reconstruction_and_ties(self):
        f = {k:[dict(cisi=str(k))] for k in [1,2,3,4,2465]}
        seq = [cp.LINE,cp.LINE,cp.START+('176',),cp.START+('231',),cp.FISH]
        t = [(q,k,'A','TAB','Fair') for k,q in zip(f,seq)]
        row = next(r for r in cp.transfer(t,f,set()) if r[1]==cp.string(cp.LINE))
        self.assertEqual(row[2:7],['1 2',2,'176 231',0,0])
        choices=list(cp.completions(t,set()))
        self.assertIn(['all',cp.string(cp.LINE),1,'end',1],choices)

    def test_order_requires_a_pair(self):
        self.assertEqual(cp.stroke_order(('032','700')),'strokes first')
        self.assertEqual(cp.stroke_order(('700','034')),'700 first')
        self.assertFalse(cp.stroke_order(('700','034','700')))
        self.assertFalse(cp.stroke_order(('003','700')))

    def test_withhold_every_copy_and_both_partners(self):
        a=cp.string(cp.LINE)
        b=a+' 055'
        rows=[[1,'one',a,'032 700',1,'strokes first'],
              [2,'two',a,'034 700',1,'strokes first'],
              [3,'three',b,'700 034',1,'700 first']]
        out=list(cp.order_test(rows+rows))
        self.assertEqual(len(out),3)
        self.assertEqual(out[0][-4:],[3,1,'700 first',0])
        self.assertEqual(out[-1][-4:],[3,2,'strokes first',0])
