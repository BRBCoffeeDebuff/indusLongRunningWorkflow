"""Test the offline reference tables and evidence paths."""
import csv
import json
import unittest
from collections import Counter

from knowledge_graph import load
from script_references import OLD_TAMIL, OUT, unicode_id


class ScriptReferences(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.db = load()
        cls.addClassCleanup(cls.db.close)
        with (OUT / 'glyphs.csv').open(encoding='utf-8') as f:
            cls.refs = {r['unicode']: r for r in csv.DictReader(f)}
        with (OUT / 'scores.csv').open(encoding='utf-8') as f:
            cls.scores = list(csv.DictReader(f))

    def test_inventory(self):
        self.assertEqual(Counter(r['script'] for r in self.refs.values()),
                         {'Egyptian': 1072, 'Tamil': 72, 'Tamil Supplement': 51, 'Tamil-Brahmi': 9})
        for uid, ref in self.refs.items():
            self.assertEqual(unicode_id(ord(ref['glyph'])), uid)
            row = self.db.execute('SELECT properties FROM nodes WHERE id=?', ('kg:glyph:' + uid,)).fetchone()
            props = json.loads(row[0])
            for k, v in ref.items():
                if k != 'tamil_counterpart' and v:
                    self.assertEqual(props[k], v)

    def test_egyptian_joins(self):
        links = self.db.execute("""SELECT src,dst FROM edges WHERE kind='unicode_entry'""").fetchall()
        self.assertEqual(len(links), 1071)
        for src, dst in links:
            self.assertEqual(src, 'Egyptian:' + self.refs[dst.split(':')[-1]]['kEH_UniK'])
        self.assertEqual(self.refs['U+133C9']['kEH_Func'], 'Classifier wine')
        self.assertEqual(self.refs['U+13008']['kEH_Func'], '')
        self.assertEqual(self.db.execute("""SELECT count(*) FROM edges e JOIN edges r ON e.dst=r.src
            WHERE e.kind='visual_candidate' AND r.kind='unicode_entry'""").fetchone()[0], 2145)

    def test_tamil_counterparts(self):
        pairs = set(self.db.execute("SELECT src,dst FROM edges WHERE kind='tamil_counterpart'"))
        self.assertEqual(pairs, {('kg:glyph:' + unicode_id(a), 'kg:glyph:' + unicode_id(b))
                                 for a, b in OLD_TAMIL.items()})
        self.assertEqual(self.refs['U+11036']['tamil_counterpart'], 'U+0BB1')

    def test_shape_screen(self):
        self.assertEqual(len({(r['orientation'], r['indus']) for r in self.scores}), 1430)
        kept = [r for r in self.scores if r['reciprocal_both'] == '1']
        self.assertEqual(Counter(r['orientation'] for r in kept), dict(upright=19, reflected=23))
        links = list(self.db.execute("SELECT src,dst,properties FROM edges WHERE kind='tamil_shape_candidate'"))
        self.assertEqual(len(links), 19)
        for src, dst, raw in links:
            props = json.loads(raw)
            self.assertTrue(props['not_semantic_equivalence'])
            row = self.scores[props['row'] - 1]
            self.assertEqual((row['orientation'], row['reciprocal_both']), ('upright', '1'))
            self.assertEqual(row['first'], row['second'])
            self.assertFalse(self.refs[row['first']]['category'].startswith('M'))
            self.assertEqual((src, dst), ('Indus:' + row['indus'], 'kg:glyph:' + row['first']))
        self.assertFalse(any(src == 'Indus:798' for src, _, _ in links))
