import random
import unittest
from collections import Counter

import seal_styles as style


def row(seq, site='H', group='A', motif='Bull1:J'):
    return dict(seq=tuple(seq.split()), site=site, group=group, motif=motif, tier='II')


class Styles(unittest.TestCase):
    def test_membership(self):
        main = [(code, name, tier) for code, name, tier, extra in style.group_rows() if not extra]
        self.assertEqual(len({code for code, *_ in main}), 180)
        self.assertEqual(len({name for _, name, _ in main}), 55)
        self.assertEqual(Counter(tier for _, _, tier in main), {'I': 21, 'II': 63, 'III': 96})
        self.assertEqual([code for code, _, _, extra in style.group_rows() if extra], ['M1711'])

    def test_adjacent_and_whole(self):
        x = row('100 110 120')
        self.assertEqual(style.compare(x, row('120 110 100')), (1, 1, 1, 1))
        self.assertEqual(style.compare(x, row('120 100', motif='Bull1')), (0, 1, 0, 0))
        self.assertEqual(style.compare(x, row('110 120 160')), (1, 1, 0, 1))
        self.assertEqual(style.chunks(('010', '020', '010')), {('010', '020')})
        self.assertEqual(style.compare(row('010 020', motif='Bull1'),
                                       row('010 020', motif='Bull1'))[-1], 0)

    def test_shuffle(self):
        data = [row('100 200'), row('200 100', group='B'), row('400 500', site='L'),
                row('100 200 300')]
        self.assertEqual(style.strata(data, True), [[0, 1]])
        self.assertEqual(style.strata(data, False), [[0, 1, 3]])
        self.assertEqual(style.links(data), [(0, 2), (0, 3), (2, 3)])
        order = list(range(4))
        style.permute(order, style.strata(data, True), random.Random(2))
        self.assertEqual(order, [1, 0, 2, 3])
        score = next(style.simulate(data, True, n=10))
        self.assertEqual(score[-5:], (1, 1, 10, 10, 1))

    def test_carrier(self):
        self.assertEqual(style.carrier(['003', '154', '019', '200', '155', '031']),
                         [(0, '003', '154'), (1, '154', '019'), (4, '155', '031')])
        self.assertEqual(style.carrier(['156', '020', '154', '010']), [])

    def test_tablet_link(self):
        fields = {k: [{}] for k in range(6)}
        fields[5].append({})
        clean = [(tuple(q.split()), k, 'H', m, 'Good') for k, m, q in [
            (0, 'SEAL', '003 120'), (1, 'SEAL', '120 340 120'),
            (2, 'SEAL', '120 340 777 120'), (3, 'TAB', '032 700'),
            (3, 'TAB', '120 340 120'), (4, 'TAB', '700 033'),
            (5, 'SEAL', '120 003')]]
        base = [dict(group='A', key=k) for k in (0, 1)]
        rows = list(style.bridges(fields, clean, base))
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0], (0, 1, 'same', '120', '003', '120 340 120', 3, '032', 0))
        self.assertEqual(rows[1][-3:], ('', '', ''))
        clean[1] = (('560', '340', '120'), 1, 'H', 'SEAL', 'Good')
        clean[4] = (('120', '340', '560'), 4, 'H', 'TAB', 'Good')
        self.assertEqual(next(style.bridges(fields, clean, base))[-3:], (4, '033', 1))

    def test_background(self):
        fields = {1: [dict(cisi='H', type='TAB:I'), {}]}
        lines = [(q, 1, 'Harappa', 'TAB', 'Poor') for q in
                 [('700', '034'), ('156', '435', '255')]]
        self.assertEqual(list(style.background(fields, lines)), [(1, 'H', '034', '156 435 255')])
        self.assertEqual(list(style.background(fields, lines[:1])), [])
        fields[1].append({})
        self.assertEqual(list(style.background(fields, lines)), [])

    def test_complete_counterparts(self):
        meta = {k: [dict(cisi=str(k), type='TAG', text='test', **dict.fromkeys(
            ['area-section', 'block-house', 'room-grid', 'depth', 'phase'], '-'))] for k in range(4)}
        clean = [(tuple(q.split()), k, 'H', m, 'Fair') for k, m, q in [
            (0, 'TAG', '156 003'), (1, 'SEAL', '003 156'),
            (2, 'TAB', '156 003'), (3, 'TAB', '156 003 240')]]
        self.assertEqual(next(style.impressions(meta, clean))[-2:], ('1', '2'))
        self.assertEqual([r[-2] for r in style.tablet_lines(meta, clean)], ['1', ''])
