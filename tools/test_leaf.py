import unittest

from leaf import (INDEX, cuts, edges, endings, normalize_count_fields, outcomes, records,
                  same_height_free, supports, variants)


def field(k, text, m='TAB', grade='Fair'):
    return tuple(text.split()), k, 'Harappa', m, grade


class TestLeaf(unittest.TestCase):
    def test_no_join_across_keys_or_omit(self):
        x, y = ('400', '097'), ('700', '004')
        data = [field(1, '400 097', 'SEAL'), field(2, '700 004'), field(3, '400 097'),
                field(4, '700 004'), field(4, '400 097')]
        self.assertEqual(supports(x, y, *records(data), {4}), ({1}, {2}, set(), set()))
        self.assertEqual(supports(y, x, *records(data), set())[2], {4})

    def test_height_rule(self):
        a = ('700', '004')
        self.assertTrue(same_height_free(a, ('700', '034')))
        for b in [('700', '033'), ('740', '034'), ('700', '034', '114')]:
            self.assertFalse(same_height_free(a, b))
        self.assertFalse(same_height_free(('004',), ('034',)))

    def test_cuts_and_identity(self):
        data = [field(1, '400 097 700 004'), field(2, '400 097 700 004'),
                field(3, '700 034'), field(3, '400 097'), field(4, '700 033'), field(4, '400 097')]
        rows = list(cuts(data))
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[1][8:], ('', '3'))
        self.assertEqual(list(edges(data))[0][7:], ('', '3', '4'))
        self.assertEqual([(q, i) for q, i, *x in variants(data) if x[-1]],
                         [('400 097 700 004', 2), ('400 097 700 034', 2)])

    def test_reorder_only_an_isolated_count(self):
        data = [field(1, '034 700'), field(2, '097 034 700'), field(3, '034 740')]
        self.assertEqual(normalize_count_fields(data), [field(1, '700 034'), *data[1:]])

    def test_rod_readings(self):
        data = [field(1, '151 097', 'SEAL'), field(2, '700 034'), field(3, '700 033')]
        self.assertEqual([(q, x, y) for q, i, x, y, *_ in variants(data) if x and y],
                         [('151 097 700 034', '1', '2'), ('151 097 700 033', '1', '3')])

    def test_records_and_condition(self):
        data = [field(k, t, grade='Poor' if k == 2 else 'Fair')
                for k in (1, 2, 3) for t in ('700 034', '400 097')]
        meta = {k: [{'type': 'TAB:B', 'cisi': 'X'}] * n for k, n in [(1, 2), (2, 2), (3, 3)]}
        self.assertEqual([(g, k) for g, _, _, _, k, *_ in endings(meta, data)],
                         [('all', 1), ('all', 2), ('fair_plus', 1)])

    def test_unknowns_and_index_case(self):
        rows = [(k, 'X', 'site', 'class', 'clay', 'Poor', '-', '382', 1, 0, 0, a, a, a)
                for k, a in [(1, ''), (2, '20'), (INDEX, '30')]]
        result = {r[:4]: r[4:] for r in outcomes(rows)}
        self.assertEqual(result['leaf', 'matched', 1, 'record'], (2, 0, 0, 2, 1, 1, 1, 0))
        self.assertEqual(result['leaf', 'matched', 1, 'design'], (1, 0, 0, 1, 1, 1, 1, 0))
