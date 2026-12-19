"""Source-of-truth checks that need no database credentials."""
import hashlib
import io
import json
import unittest
from contextlib import redirect_stdout

from knowledge_graph import empty_graph
from neon_export import TABLES, decode_row, queries, receive, rows

BRANCH = 'br-test'


def stream(db, offsets=None):
    yield json.dumps(['indus-export-v1', 'indus_kg', BRANCH, 'on', 'repeatable read'])
    for table in TABLES:
        data = list(rows(db, table))
        sha = hashlib.sha256(''.join(r + '\n' for r in data).encode()).hexdigest()
        extra = [r for r in data if int(json.loads(r)[0]) > (offsets or {}).get(table, 0)]
        yield json.dumps([table, len(data), sha, len(extra)])
        yield from extra
    yield '["complete"]'


class NeonExportTests(unittest.TestCase):
    def setUp(self):
        self.source, self.local = empty_graph(), empty_graph()
        self.addCleanup(self.source.close)
        self.addCleanup(self.local.close)
        self.source.executescript("""
            INSERT INTO nodes VALUES ('Indus:031','sign','{"code": "031"}');
            INSERT INTO nodes VALUES ('kg:record:test','text','["ற", "𓏉"]');
            INSERT INTO edges VALUES ('kg:record:test','Indus:031','sign','{"position":1}');
            INSERT INTO edges VALUES ('kg:record:test','Indus:031','sign','{"position":2}');
            INSERT INTO catalog VALUES ('','','','blank',0,NULL,'');
            INSERT INTO catalog VALUES (1,'C-54','SEAL','clean',1,'031','031');
            INSERT INTO occurrence VALUES (1,0,'031',NULL);
            INSERT INTO anchors VALUES (1,'C-54','A','scan','check','two cuts');
            INSERT INTO source VALUES ('hash','revision','3.12');
        """)
        self.enterContext(redirect_stdout(io.StringIO()))

    def test_roundtrip_then_append(self):
        receive(self.local, stream(self.source), BRANCH)
        for name in TABLES:
            q = f'SELECT rowid,* FROM {name} ORDER BY rowid'
            self.assertEqual(list(self.source.execute(q)), list(self.local.execute(q)))
        offsets = {k: self.local.execute(f'SELECT max(rowid) FROM {k}').fetchone()[0] for k in TABLES}
        self.source.execute("INSERT INTO nodes(rowid,id,kind,properties) VALUES (7,'live','evidence','{}')")
        receive(self.local, stream(self.source, offsets), BRANCH)
        self.assertEqual(list(rows(self.source, 'nodes')), list(rows(self.local, 'nodes')))

    def test_stale_cache_cannot_erase_edits(self):
        receive(self.local, stream(self.source), BRANCH)
        self.source.execute("UPDATE nodes SET kind='revised' WHERE id='Indus:031'")
        self.source.execute("INSERT INTO nodes VALUES ('new','evidence','{}')")
        with self.assertRaisesRegex(ValueError, 'differs from Neon'):
            receive(self.local, stream(self.source, {'nodes': 2}), BRANCH)
        self.assertEqual(self.local.execute('SELECT count(*) FROM nodes').fetchone()[0], 2)

    def test_wrong_branch_or_truncated_input(self):
        data = list(stream(self.source))
        with self.assertRaisesRegex(ValueError, 'Wrong Neon'):
            receive(self.local, data, 'br-another')
        for bad in (data[:-1], data[:5], data + ['unexpected']):
            with self.assertRaises(ValueError):
                receive(self.local, bad, BRANCH)
            self.assertEqual(self.local.execute('SELECT count(*) FROM nodes').fetchone()[0], 0)

    def test_only_public_data(self):
        sql = list(queries(self.local))
        self.assertTrue(all(q.startswith('SELECT ') for q in sql))
        self.assertFalse(any('attachments' in q or 'SELECT *' in q for q in sql))
        with self.assertRaisesRegex(ValueError, 'credential'):
            decode_row('nodes', ['1', 'asset', 'file', '{"url":"?X-Amz-Signature=example"}'])
