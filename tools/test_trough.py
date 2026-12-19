import unittest

from trough import ENDING, alternatives, comparisons, counts, face, ratios, register, transfer


class Trough(unittest.TestCase):
    def test_group_order_and_edge(self):
        self.assertEqual(face(('712', '840') + ENDING), 'ending')
        self.assertEqual(face(ENDING + ('220',)), 'other440')
        self.assertEqual(face(('740', '100', '440')), 'other440')
        self.assertEqual(face(('400', '740', '016')), 'other400_740')
        self.assertEqual(face(('400', '032', '740')), 'rest')

    def test_multiple_impressions_and_missing_reverse(self):
        rows = [(ENDING, 1, 'Fair', 'Gavi', 'ending'),
                (ENDING, 2, 'Poor', '-', 'ending')]
        self.assertEqual(counts(rows), (2, 2, 1, 1, 1, 1))
        self.assertEqual(list(alternatives(rows)), [])
        rows.append((('712', '840') + ENDING, 3, 'Poor', 'Gavi+Bult', 'ending'))
        self.assertEqual(list(alternatives(rows))[0][1:7], (3, 3, 1, 2, 2, 2))
        self.assertEqual(list(comparisons(rows))[4][2:], (1, 1, 0, 1, 1, 1))

    def test_single_field_vs_sequence(self):
        data = [(('440',), 1, 'Harappa', 'POT', 'Poor'),
                (('440',), 2, 'Harappa', 'POT', 'Fair'),
                (ENDING, 3, 'Harappa', 'TAB', 'Good')]
        self.assertEqual(list(transfer(data)), [('440', 'POT', 2, 2, 1, 2, 1),
                                              ('440', 'TAB', 1, 1, 1, 0, 0)])

    def test_mismatched_key(self):
        fields = {1: [{'cisi': 'H-167', 'site': 'Harappa', 'excavation-idno': '-470a',
                       'text': '+000+', 'complete': 'N'}]}
        other = {1: dict(site='Mohenjo-daro', cisi='<  ', excavation='DK14921',
                         text_code='+740-176+', m77id='2181')}
        first = next(register(fields, other, [1]))
        self.assertEqual((first[1], first[7], first[-1]), ('H-167', 'Mohenjo-daro', 0))

    def test_separate_print_scales(self):
        dims = [(14, 13.5), (14, 11.4), (26.7, 15.2), (25, 14.5)]
        fields = {n: [{'cisi': f'H-{n}', 'horizontal(mm)': w, 'vertical(mm)': h}]
                  for n, (w, h) in enumerate(dims, 169)}
        ref = list(ratios(fields))
        self.assertEqual(len(ref), 9)
        self.assertEqual(ref[-1][-2:], (172.17, 23.78))
