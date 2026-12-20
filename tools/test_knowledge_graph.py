"""Run against the published graph without downloading either source export."""
import hashlib
import json
import unittest

from knowledge_graph import OLD, ORIGINAL_NODES, checked_key, encoded, load


class GraphTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = load()
        cls.addClassCleanup(cls.db.close)

    def test_historical_records_preserved(self):
        # Row digests of the original Study 96 tables, before adding any repository links.
        for table, condition, digest in [
            ('nodes', ORIGINAL_NODES, '823ba4bb290c424aff2180b731a8162b1b23c1b78ee8c2d99c6f13e56aeccd18'),
            ('edges', OLD, '707847c097f098588cac75ea50cc0a5872520b6ea35c57d197ae34b1f753c179')
        ]:
            actual = hashlib.sha256()
            for row in self.db.execute(f'SELECT * FROM {table} WHERE {condition} ORDER BY rowid'):
                actual.update((encoded(row) + '\n').encode())
            self.assertEqual(actual.hexdigest(), digest)
        columns = [row[1] for row in self.db.execute('PRAGMA table_info(catalog)')]
        self.assertNotIn('raw_json', columns)

    def test_join_requires_label_and_consistent_site(self):
        fields = {64: [{'cisi': 'C-54', 'site': 'Chanhu-daro'}]}
        row = {'key': '64', 'cisi': 'C-54'}
        self.assertEqual(checked_key(row, fields), 64)
        for changed in [dict(site='Harappa'), dict(cisi='C-53'), dict(key='65'),
                        dict(cisi='?'), dict(cisi='', label='C-54'), dict(key='64.1')]:
            self.assertIsNone(checked_key(dict(row, **changed), fields))

    def test_disc_keeps_both_fields(self):
        row = self.db.execute("""SELECT n.properties FROM nodes n JOIN edges e ON e.src=n.id
            WHERE e.kind='catalogue_cross_reference' AND e.dst='artifact_record:1273'
            AND n.id='phase96:export:1273'""").fetchone()
        self.assertEqual(json.loads(row[0])['fields'], ['+400-740-920-320-233-240-798+', '+700-033+'])

    def test_edition_to_sign(self):
        rows = self.db.execute("""SELECT a.dst, a.properties, b.dst FROM edges a JOIN edges b ON a.dst=b.src
            WHERE a.src='kg:table:144:editions' AND a.kind='mentions_record'
            AND b.kind='transcribed_sign' AND a.dst='kg:record:64'
            ORDER BY json_extract(b.properties,'$.position')""").fetchall()
        self.assertEqual(json.loads(rows[0][1])['rows'], [1])
        self.assertEqual([r[2][6:] for r in rows], '842 032 031 592 031 060 920'.split())
        self.assertFalse(self.db.execute("""SELECT 1 FROM edges WHERE kind='transcribed_sign'
            AND dst IN ('Indus:000','Indus:999')""").fetchone())

    def test_rod_retains_both_readings(self):
        rows = self.db.execute('''SELECT e.dst, e.properties, n.properties
            FROM edges e JOIN nodes n ON e.dst=n.id
            WHERE src='kg:find:MD:DK5081' AND e.kind='catalogued_as' ORDER BY e.dst''')
        self.assertEqual([(name, json.loads(edge)['central_codes'], json.loads(node)['excavation'])
                          for name, edge, node in rows],
                         [('artifact_record:2301', '122', 'DK5081'),
                          ('artifact_record:4045', '095 550', 'DK5081')])
        claim, props = self.db.execute('''SELECT n.properties, e.properties
            FROM nodes n JOIN edges e ON e.src=n.id
            WHERE n.id='kg:claim:145:gesture' AND e.kind='functional_analogy'
            AND e.dst='kg:glyph:U+130A0' ''').fetchone()
        self.assertFalse(json.loads(claim)['translation_established'])
        self.assertTrue(json.loads(props)['not_semantic_equivalence'])

    def test_comparisons_keep_donor_and_warning(self):
        rows = self.db.execute("""SELECT n.properties,e.properties FROM edges e JOIN nodes n ON e.dst=n.id
            WHERE e.kind='shape_comparison' AND e.src='Indus:798'""").fetchall()
        self.assertCountEqual([json.loads(n)['reference'] for n, e in rows], ['Sumerian', 'Linear B'] * 2)
        for _, raw in rows:
            edge = json.loads(raw)
            self.assertTrue(edge['not_semantic_equivalence'])
            self.assertEqual(edge['table'], 'kg:table:100:matches')


if __name__ == '__main__':
    unittest.main()
