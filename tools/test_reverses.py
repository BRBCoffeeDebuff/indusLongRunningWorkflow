"""Study 135. Design holdout and the distinction between layout and number."""
import unittest

from reverses import holdout, paired, presence, report, simple, trials


def record(q, y, k):
    return dict(status='paired', medium='relief', companion=q, strokes=y, key=k, grade='Fair')


class Reverses(unittest.TestCase):
    def test_room_copies_have_no_vote_on_themselves(self):
        data = [record('151 740 221', 4, 506), record('151 740 222', 4, 508),
                record('151 740 222', 4, 509), record('151 740 235', 4, 784)]
        a, b = holdout(paired(data), 3, 'end')
        self.assertEqual(a['keys'], '506 508 509')
        self.assertEqual(a['witness_keys'], '784')
        self.assertEqual(b['witnesses'], 1)
        self.assertEqual(report([a, b], 2)[2], 0)
        self.assertFalse(paired(data, mode='outside'))

    def test_two_different_outcomes(self):
        data = [record('400 236 220', 2, 1), record('400 236 220', 3, 2),
                record('400 236 233', 3, 3)]
        a, b = holdout(paired(data), 3, 'end')
        self.assertEqual((a['truth'], a['votes'], a['result']), ('2 3', '3', 'partial'))
        self.assertEqual(b['result'], 'tie')
        self.assertEqual(b['control'], 'tie')
        self.assertEqual(report([a, b], 1)[2:8], (1, 1, 2, 1, 1, 0))

    def test_two_witnesses_and_length(self):
        data = [record('400 740 176', 3, 1), record('400 740 382', 4, 2),
                record('400 740 717', 4, 3), record('400 740 176 235', 2, 4)]
        a, b, c = holdout(paired(data), 3, 'end')
        self.assertEqual(a['result'], 'wrong')
        self.assertEqual(a['witness_keys'], '2 3')
        self.assertEqual(report([a, b, c], 2)[:6], (3, 3, 1, 1, 1, 0))

    def test_count_type_and_position(self):
        self.assertEqual(simple(('700', '004')), 0)
        self.assertEqual(simple(('004', '700'), True), 4)
        self.assertEqual(simple(('036', '700')), 6)
        self.assertEqual(simple(('700', '033', '690'), True), 0)

    def test_no_prediction_from_same_object(self):
        fields = {1: [dict(cisi='X', type='TAB:B')] * 2}
        clean = [(('400', '740', x), 1, 'Harappa', 'TAB', 'Good') for x in ('176', '717')]
        a, b = presence(fields, list(trials(fields, {}, clean)))
        self.assertEqual((a['call'], b['call']), ('none', 'none'))
        self.assertFalse(list(trials(fields, {1: {'notes': 'reconstructed'}}, clean)))

    def test_exclude_every_key_for_held_line(self):
        fields = {k: [dict(cisi=str(k))] for k in (1, 2)}
        x, y = ('400', '740', '176'), ('400', '740', '717')
        data = [(1, x, y), (1, y, x), (2, x, ('700', '033'))]
        a, b, c = presence(fields, data)
        self.assertEqual((a['call'], b['call'], c['call']), ('none', 'none', 'yes'))
