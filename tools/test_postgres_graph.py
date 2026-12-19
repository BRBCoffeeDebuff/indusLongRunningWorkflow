"""Offline checks for generating a PostgreSQL import from the published graph."""
import json
import re
import sqlite3
import unittest

from postgres_graph import SNAPSHOT, TABLES, append, batch, batches, encoded, load, rows, schema, snapshot_hash, verify


class PostgresGraphTests(unittest.TestCase):
    def test_quoted_payload(self):
        # A source can contain apostrophes, SQL punctuation and dollar quote markers.
        values = ['1', 'some:node', 'label', encoded({"observation": "ŠE's $kg$; $kgx$\n\\."})]
        sql = batch('nodes', [encoded(values)])
        tag = '$kgxx$'
        self.assertEqual(sql.count(tag), 2)
        self.assertEqual(json.loads(sql.split(tag)[1]), [values])

    def test_repeated_rows(self):
        db = sqlite3.connect(':memory:')
        self.addCleanup(db.close)
        db.execute('CREATE TABLE edges (src, dst, kind, properties)')
        db.executemany('INSERT INTO edges VALUES (?,?,?,?)', [('a', 'b', 'sign', '{}')] * 2)
        statements = list(batches(db, 'edges', limit=1))
        self.assertEqual(len(statements), 2)
        for i, sql in enumerate(statements, 1):
            self.assertEqual(json.loads(sql.split('$kg$')[1]), [[str(i), 'a', 'b', 'sign', '{}']])

    def test_append_refuses_changed_prefix(self):
        db = load()
        self.addCleanup(db.close)
        db.execute("UPDATE nodes SET kind='test_change' WHERE rowid=1")
        with self.assertRaisesRegex(ValueError, 'Non-append change in nodes'):
            next(append(db, snapshot_hash(), SNAPSHOT))

    def test_export_surface(self):
        self.assertRegex(snapshot_hash(), r'^[0-9a-f]{64}$')
        db = load()
        self.addCleanup(db.close)
        ddl = '\n'.join(schema())
        for table, columns in TABLES.items():
            self.assertIn('CREATE TABLE kg.' + table + ' (', ddl)
            self.assertEqual([r[1] for r in db.execute(f'PRAGMA table_info({table})')], columns.split())
        blank = next(json.loads(row) for row in rows(db, 'catalog') if json.loads(row)[1] == '')
        self.assertEqual(blank[4:], ['blank', '0', None, ''])
        verification = verify(db)
        self.assertEqual(set(re.findall(r'FROM kg\.(\w+)', verification)), set(TABLES))
        self.assertTrue(verification.startswith('SELECT '))
        self.assertNotIn('INSERT', verification)


if __name__ == '__main__':
    unittest.main()
