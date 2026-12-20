"""Check an offline export, or model proposed study links outside the release directory."""
import argparse
import csv
import gzip
import hashlib
import io
import json
import re
import sqlite3
import zipfile
from collections import defaultdict
from pathlib import Path

from boundaries import read
from graph_schema import coverage, vocabulary

ROOT = Path(__file__).resolve().parents[1]
GRAPH = ROOT / 'graph'
SNAPSHOT = GRAPH / 'indus.sqlite.gz'
VIEWER = GRAPH / 'explore.zip'
ARCHIVE_HASH = '3d2f5697a73a2b85e4bd1c9f8d89318519a1f59300bfc1c59e11c716e029fd36'
BASE = {'nodes': 45444, 'edges': 130812}
CATALOG = 'id,alias,carrier,reason,legacy,ordered,template'
OLD = f"rowid BETWEEN 1 AND {BASE['edges']}"
ORIGINAL_NODES = f"rowid BETWEEN 1 AND {BASE['nodes']}"


def encoded(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':'), sort_keys=True)


def load(path=SNAPSHOT):
    db = sqlite3.connect(':memory:')
    db.deserialize(gzip.decompress(path.read_bytes()))
    db.execute('PRAGMA trusted_schema=OFF')
    return db


def empty_graph():
    db = sqlite3.connect(':memory:')
    db.executescript('''
        CREATE TABLE nodes(id TEXT PRIMARY KEY,kind TEXT,properties TEXT);
        CREATE TABLE edges(src TEXT,dst TEXT,kind TEXT,properties TEXT);
        CREATE INDEX edge_src ON edges(src);
        CREATE INDEX edge_dst ON edges(dst);
        CREATE TABLE catalog(id PRIMARY KEY,alias,carrier,reason,legacy,ordered,template);
        CREATE TABLE occurrence(record,raw_pos,sign,ordered_pos,PRIMARY KEY(record,raw_pos));
        CREATE TABLE anchors(record,alias,face,source,status,observation);
        CREATE TABLE source(sha256,revision,python);
    ''')
    return db


def historical(source):
    """Use the original research rows only when modelling a proposal."""
    db = empty_graph()
    for name, columns, condition in (
        ('nodes', '*', ORIGINAL_NODES), ('edges', '*', OLD),
        ('catalog', CATALOG, '1'), ('occurrence', '*', '1'),
        ('anchors', '*', '1'), ('source', '*', '1')
    ):
        items = source.execute(f'SELECT {columns} FROM {name} WHERE {condition} ORDER BY rowid')
        params = ','.join('?' for _ in items.description)
        result = db.executemany(f'INSERT INTO {name} VALUES ({params})', items)
        if name in BASE and result.rowcount != BASE[name]:
            raise ValueError(f'Unexpected archive size in {name}')
    return db


def checked_key(row, fields):
    """Only pair explicit keys with their own exact, non-placeholder labels."""
    label = next((row[h] for h in ('cisi', 'object', 'label', 'tablet') if h in row), None)
    key = row.get('key') or ''
    if not key.isdecimal() or label in (None, '', '-', '?'):
        return
    records = fields.get(int(key))
    if records and label == records[0]['cisi'] and row.get('site', records[0]['site']) == records[0]['site']:
        return int(key)


def extend_scripts(node, edge, ids):
    """Link the published reference tables without rewriting the historical sign nodes."""
    folder = GRAPH / 'scripts'
    with (folder / 'glyphs.csv').open(encoding='utf-8', newline='') as f:
        refs = {r['unicode']: r for r in csv.DictReader(f)}
    with (folder / 'scores.csv').open(encoding='utf-8', newline='') as f:
        scores = list(csv.DictReader(f))
    total = {view: sum(r['reciprocal_both'] == '1' and r['orientation'] == view for r in scores)
             for view in ('upright', 'reflected')}
    groups = {}
    descriptions = {
        'Egyptian': 'Egyptian hieroglyphs · U+13000–U+1342F',
        'Tamil': 'Tamil · letters, signs and numerals',
        'Tamil Supplement': 'Tamil Supplement · fractions, units and symbols',
        'Tamil-Brahmi': 'Tamil-Brahmi · nine Old Tamil extensions',
    }
    ucd = 'https://www.unicode.org/Public/17.0.0/ucd/'
    licence = node('kg:source:unicode17', 'reference_source', title='Unicode 17.0.0',
                   source=ucd, path='graph/scripts/UNICODE-LICENSE.txt',
                   license=(folder / 'UNICODE-LICENSE.txt').read_text(encoding='utf-8'))
    for script, title in descriptions.items():
        groups[script] = node('kg:script:' + script.replace(' ', '_'), 'script_inventory',
                              title=title, source=ucd + 'UnicodeData.txt',
                              path='graph/scripts/README.md')
        edge(groups[script], 'reference_source', licence)
    edge('phase54:comparator:TB', 'discusses_script', groups['Tamil-Brahmi'])
    edge(groups['Tamil'], 'supplement', groups['Tamil Supplement'])
    for i, (code, ref) in enumerate(refs.items(), 1):
        script = ref['script']
        props = {k: v for k, v in ref.items() if v and k != 'tamil_counterpart'}
        props['source'] = ucd + ('Unikemet.txt' if script == 'Egyptian' else 'UnicodeData.txt')
        uid = node('kg:glyph:' + code, 'reference_character', **props)
        edge(groups[script], 'contains_glyph', uid, path='graph/scripts/glyphs.csv', row=i)
        if script == 'Egyptian':
            legacy = 'Egyptian:' + ref['kEH_UniK']
            if legacy in ids:
                edge(legacy, 'unicode_entry', uid, catalogue_id=ref['kEH_UniK'])
            elif legacy != 'Egyptian:Z016H':
                raise ValueError('Unresolved historical sign ' + legacy)
        if ref['tamil_counterpart']:
            edge(uid, 'tamil_counterpart', 'kg:glyph:' + ref['tamil_counterpart'],
                 basis='Corresponding letter or mark function in the two scripts',
                 path='graph/scripts/README.md')
    icit = ('https://github.com/tejesh-raut/indus-valley-script/blob/'
            '8dc5837469bc6694c05f9b310eee90b08399df9e/icit/full/S')
    for i, row in enumerate(scores, 1):
        if row['orientation'] == 'upright' and row['reciprocal_both'] == '1':
            if row['first'] != row['second']:
                raise ValueError('Unstable comparison')
            edge('Indus:' + row['indus'], 'tamil_shape_candidate', 'kg:glyph:' + row['first'],
                 cosine_first=float(row['cosine_first']), cosine_second=float(row['cosine_second']),
                 indus_image=icit + row['indus'] + '.jpg',
                 upright_pairs=total['upright'], reflected_pairs=total['reflected'],
                 path='graph/scripts/scores.csv', row=i, not_semantic_equivalence=True)


def extend(db, data):
    fields, catalogue, _ = read(data)
    ids = {r[0] for r in db.execute('SELECT id FROM nodes')}
    records = {}

    def node(uid, kind, **properties):
        db.execute('INSERT INTO nodes VALUES(?,?,?)', (uid, kind, encoded(properties)))
        ids.add(uid)
        return uid

    def edge(src, kind, dst, **properties):
        props = encoded(dict(properties, origin='repository'))
        db.execute('INSERT INTO edges VALUES(?,?,?,?)', (src, dst, kind, props))

    def record(key):
        if key in records:
            return records[key]
        first = fields[key][0]
        label, site = first['cisi'], first['site']
        uid = f'phase96:export:{key}'
        if uid not in ids:
            uid = node(f'kg:record:{key}', 'transcription_record', key=key, label=label,
                       site=site, fields=[r['text'] for r in fields[key]], material=first['material'],
                       medium=first['type'], excavation=first['excavation-idno'])
            legacy = db.execute('SELECT alias FROM catalog WHERE id=?', (key,)).fetchone()
            if legacy == (label,) and catalogue.get(key, {}).get('site') == site:
                edge(uid, 'catalogue_cross_reference', f'artifact_record:{key}')
        else:
            old, = db.execute('SELECT properties FROM nodes WHERE id=?', (uid,)).fetchone()
            props = json.loads(old)
            if (props['label'], props['site'], props['fields']) != (label, site, [r['text'] for r in fields[key]]):
                raise ValueError(f'Different field record for {key}')
        records[key] = uid
        for field in fields[key]:
            for line, text in enumerate(field['text'].split('/'), 1):
                for pos, code in enumerate(re.findall(r'\d{3}', text), 1):
                    if code not in ('000', '999'):
                        edge(uid, 'transcribed_sign', 'Indus:' + code, field=field['id'],
                             line=line, position=pos, condition=field['condition'])
        return uid

    for folder in sorted((ROOT / 'docs/studies').glob('[0-9][0-9][0-9]-*')):
        num = folder.name[:3]
        report = folder / 'README.md'
        title = report.read_text(encoding='utf-8').splitlines()[0].lstrip('# ')
        study = node('kg:study:' + num, 'published_study', title=title,
                     path=report.relative_to(ROOT).as_posix())
        if num in ('094', '095', '096'):
            edge(study, 'documents', f'phase{int(num)}:study')
        if num == '093':
            for key, in db.execute("SELECT id FROM nodes WHERE id GLOB 'phase93:*' ORDER BY id"):
                edge(study, 'includes_evidence', key)
        for path in sorted(folder.glob('*.csv')):
            with path.open(encoding='utf-8-sig', newline='') as stream:
                rows = list(csv.DictReader(stream))
            table = node(f'kg:table:{num}:{path.stem}', 'published_table',
                         title=f'Study {int(num)} · {path.stem}', path=path.relative_to(ROOT).as_posix(),
                         rows=len(rows), sha256=hashlib.sha256(path.read_bytes()).hexdigest())
            edge(study, 'publishes', table)
            matches = defaultdict(list)
            for i, row in enumerate(rows, 1):
                if path.name == 'sources.csv':
                    ref = node(f'kg:source:{num}:{i}', 'published_reference', **row)
                    edge(table, 'lists_reference', ref, row=i)
                key = checked_key(row, fields)
                if key is not None:
                    matches[key].append(i)
                if num == '100' and path.name == 'matches.csv':
                    other = 'kg:reference:' + row['unicode']
                    if other not in ids:
                        node(other, 'comparison_glyph', **{h: row[h] for h in
                             ('reference', 'unicode', 'name', 'glyph', 'donor_reading')})
                        edge(table, 'uses_glyph', other)
                    edge('Indus:' + row['indus'], 'shape_comparison', other, rank=int(row['rank']),
                         cosine=float(row['cosine']), table=table, row=i, not_semantic_equivalence=True)
            for key, positions in matches.items():
                edge(table, 'mentions_record', record(key), rows=positions)
    extend_scripts(node, edge, ids)
    db.commit()


def audit(db):
    coverage(db)
    if db.execute('PRAGMA integrity_check').fetchone() != ('ok',):
        raise ValueError('SQLite integrity check failed')
    missing = db.execute('''SELECT e.src,e.dst FROM edges e
        LEFT JOIN nodes a ON e.src=a.id LEFT JOIN nodes b ON e.dst=b.id
        WHERE a.id IS NULL OR b.id IS NULL LIMIT 1''').fetchone()
    if missing:
        raise ValueError(f'Unresolved endpoint in {missing}')
    for table, condition in [('nodes', ORIGINAL_NODES), ('edges', OLD)]:
        count, valid, old = db.execute(
            f'SELECT count(*),sum(json_valid(properties)),sum({condition}) FROM {table}').fetchone()
        if valid != count or old != BASE[table]:
            raise ValueError(f'Invalid properties or historical count in {table}')
        print(f'{table}: {count:,} ({old:,} historical)')
    expected = {path for folder in (ROOT / 'docs/studies').glob('[0-9][0-9][0-9]-*')
                for path in [folder / 'README.md', *folder.glob('*.csv')]}
    for raw, in db.execute("SELECT properties FROM nodes WHERE kind IN ('published_table','published_study')"):
        meta = json.loads(raw)
        path = ROOT / meta['path']
        if path not in expected or not path.is_file():
            raise ValueError(f'Unexpected graph entry for {path}')
        expected.remove(path)
        if ('sha256' in meta and hashlib.sha256(path.read_bytes()).hexdigest() != meta['sha256']):
            raise ValueError(f'Outdated graph entry for {path}')
    if expected:
        raise ValueError(f'Missing study files in graph, including {min(expected)}. Check the live graph and release revision.')


def inventory(db):
    for table in BASE:
        out = io.StringIO()
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(['kind', 'count'])
        writer.writerows(db.execute(f'SELECT kind,count(*) FROM {table} GROUP BY kind ORDER BY 2 DESC,1'))
        yield GRAPH / (table + '-by-kind.csv'), out.getvalue().encode()


def viewer_html(db):
    def collect(table):
        for row in db.execute(f'SELECT * FROM {table} ORDER BY rowid'):
            yield [*row[:-1], json.loads(row[-1])]

    tables = {name: list(collect(name)) for name in BASE}
    data = encoded(dict(tables, vocabulary=vocabulary())).replace('<', r'\u003c')
    html = (GRAPH / 'viewer.html').read_text(encoding='utf-8')
    if html.count('<!--GRAPH-->') != 1:
        raise ValueError('Viewer needs exactly one graph placeholder')
    return html.replace('<!--GRAPH-->', data).encode()


def write_or_check(db, destination=None):
    audit(db)
    write = destination is not None
    if write:
        destination.mkdir(parents=True, exist_ok=False)
    else:
        destination = GRAPH
    snapshot = destination / SNAPSHOT.name
    viewer = destination / VIEWER.name
    for path, content in inventory(db):
        path = destination / path.name
        if write:
            path.write_bytes(content)
        if path.read_bytes() != content:
            raise ValueError(f'Inventory mismatch in {path}')
    if write:
        snapshot.write_bytes(gzip.compress(db.serialize(), compresslevel=6, mtime=0))
        with zipfile.ZipFile(viewer, 'w') as z:
            z.writestr(zipfile.ZipInfo('Indus graph.html'), viewer_html(db), zipfile.ZIP_DEFLATED)
    else:
        with zipfile.ZipFile(viewer) as z:
            if z.read('Indus graph.html') != viewer_html(db):
                raise ValueError('Viewer does not match graph or template')
    checks = ''.join(f'{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n' for p in (snapshot, viewer))
    manifest = destination / 'SHA256SUMS'
    if write:
        manifest.write_text(checks)
    elif manifest.read_text() != checks:
        raise ValueError('Archive checksum mismatch')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--refresh', type=Path, metavar='DATA', help='model proposed links from pinned inputs, requires --proposal DIR')
    parser.add_argument('--proposal', type=Path, metavar='DIR', help='new, unpublished proposal directory')
    parser.add_argument('--archive', type=Path, help='start a refresh from the original Study 96 archive')
    parser.add_argument('--export', type=Path, metavar='DIR', help='write SQLite, nodes.csv and edges.csv')
    args = parser.parse_args()
    if bool(args.refresh) != bool(args.proposal):
        parser.error('Use --refresh DATA with --proposal NEW_DIR only. Publish from Neon via neon_export.py.')
    if args.archive and (not args.refresh or hashlib.sha256(args.archive.read_bytes()).hexdigest() != ARCHIVE_HASH):
        parser.error('--archive requires --refresh and the exact Study 96 snapshot')
    db = load(args.archive or SNAPSHOT)
    if args.refresh:
        base = historical(db)
        db.close()
        db = base
        extend(db, args.refresh)
    write_or_check(db, args.proposal)
    if args.export:
        args.export.mkdir(parents=True, exist_ok=False)
        (args.export / 'indus.sqlite').write_bytes(db.serialize())
        for name in BASE:
            cursor = db.execute(f'SELECT * FROM {name} ORDER BY rowid')
            with (args.export / (name + '.csv')).open('w', encoding='utf-8', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([c[0] for c in cursor.description])
                writer.writerows(cursor)
    db.close()


if __name__ == '__main__':
    main()
