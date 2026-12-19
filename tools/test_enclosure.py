import unittest
from decimal import Decimal

import enclosure as e


def rows(*codes):
    return [dict(text=code, type='TAB:B', cisi='X', condition='Poor') for code in codes]


class EnclosureTests(unittest.TestCase):
    def test_no_pair_across_lines_fields_or_gaps(self):
        seq = e.parts(rows('+460/510+', '+463-000-503+', '+510+'))
        self.assertEqual(e.adjacent(seq), {('463', '000'), ('000', '503')})

    def test_opening(self):
        for code in (']740-460+', '+740-000+', '+740/460+', '+999-503+'):
            self.assertEqual(e.start(rows(code)), '')
        self.assertEqual(e.start(rows('+740-460-503[')), '740 460')

    def test_locus(self):
        b = dict(section='G. (N)', block='9A', house='', room='22', depth='-7.0')
        self.assertEqual(e.locus(b), ('G. (N)', '9A', '', '22'))
        for attr, value in [('depth', ''), ('room', '2/3'), ('block', 'Street')]:
            self.assertIsNone(e.locus(dict(b, **{attr: value})))

    def test_tally_inclusive_boundary_and_no_matching_empty_prefix(self):
        starts = ['740 460', '740 460', '', '']
        levels = list(map(Decimal, ['-4.7', '-5.2', '-5.8', '-5.8']))
        self.assertEqual(e.tally(range(4), ['a', 'a', 'a', 'b'], levels, starts),
                         (4, 6, 3, 1, 1, 1, 1))

    def test_contrast(self):
        fields = {1: rows('+740-382+', '+700-032+'), 2: rows('+700-034+', '+400-740-382+'),
                  3: rows('+400-740-382+', ']034+'), 4: rows('+740-382[', '+700-032+')}
        self.assertEqual({(a, b, c, k) for a, b, c, k, *_ in e.contrast(fields)},
                         {('740 382', 0, '032', 1), ('740 382', 1, '034', 2)})


if __name__ == '__main__':
    unittest.main()
