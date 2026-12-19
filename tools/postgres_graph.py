"""Emit a transaction for a fresh PostgreSQL schema, or read-only verification SQL."""
import argparse
import hashlib
import sys
from contextlib import closing

from knowledge_graph import GRAPH, SNAPSHOT, encoded, load

# Explicit source columns prevent a new upstream column from entering the export.
TABLES = {
    'nodes': 'id kind properties',
    'edges': 'src dst kind properties',
    'catalog': 'id alias carrier reason legacy ordered template',
    'occurrence': 'record raw_pos sign ordered_pos',
    'anchors': 'record alias face source status observation',
    'source': 'sha256 revision python',
}
INTEGERS = {'source_row', 'legacy', 'raw_pos', 'ordered_pos'}


def schema():
    for block in (GRAPH / 'postgres.sql').read_text(encoding='utf-8').strip().split('\n\n'):
        if block.count(';') != 1 or not block.endswith(';'):
            raise ValueError('Expected a single statement per block')
        yield block[:-1]


def rows(db, table):
    columns = TABLES[table].replace(' ', ',')
    for row in db.execute(f'SELECT rowid,{columns} FROM {table} ORDER BY rowid'):
        # Preserve the exact JSON text, leading zeroes in signs and nullable fields.
        yield encoded([None if v is None else str(v) for v in row])


def batch(table, data):
    columns = ['source_row', *TABLES[table].split()]
    expressions = []
    for i, name in enumerate(columns):
        dtype = 'json' if name == 'properties' else 'integer' if name in INTEGERS else 'text'
        expressions.append(f'(r->>{i})::{dtype}')
    payload = '[' + ','.join(data) + ']'
    tag = '$kg$'
    while tag in payload:
        tag = tag[:-1] + 'x$'
    return (f"INSERT INTO kg.{table} ({','.join(columns)}) SELECT {','.join(expressions)} "
            f"FROM json_array_elements({tag}{payload}{tag}::json) AS payload(r)")


def batches(db, table, limit=400_000):
    data, size = [], 0
    for row in rows(db, table):
        length = len(row.encode()) + 1
        if data and size + length > limit:
            yield batch(table, data)
            data, size = [], 0
        data.append(row)
        size += length
    if data:
        yield batch(table, data)


def snapshot_hash():
    actual = hashlib.sha256(SNAPSHOT.read_bytes()).hexdigest()
    checks = (GRAPH / 'SHA256SUMS').read_text().splitlines()
    if f'{actual}  {SNAPSHOT.name}' not in checks:
        raise ValueError('Snapshot checksum mismatch')
    return actual


def checks(db):
    """Compare every field in source row order, including SQL nulls and repeated edges."""
    for table, columns in TABLES.items():
        sha = hashlib.sha256()
        count = 0
        for row in rows(db, table):
            sha.update(row.encode() + b'\n')
            count += 1
        attrs = ','.join(f'{c}::text' for c in ['source_row', *columns.split()])
        # array_to_json uses compact UTF-8 JSON just like encoded() on strings.
        yield f"""SELECT '{table}' AS table_name, count(*) AS row_count, {count} AS expected_count,
            encode(sha256(convert_to(string_agg(array_to_json(ARRAY[{attrs}])::text
                || chr(10), '' ORDER BY source_row), 'UTF8')), 'hex') AS rows_sha256,
            '{sha.hexdigest()}' AS expected_hash FROM kg.{table}"""


def verify(db):
    return ("SELECT table_name, row_count, rows_sha256, "
            "row_count=expected_count AND rows_sha256=expected_hash AS matches FROM (\n"
            + '\nUNION ALL\n'.join(checks(db)) + '\n) AS measured')


def finish(db, digest):
    # Raise before committing a partially populated graph.
    yield f"""DO $verify$
BEGIN
    IF EXISTS (SELECT FROM ({verify(db)}) AS v WHERE matches IS NOT TRUE) THEN
        RAISE EXCEPTION 'Graph verification failed';
    END IF;
END
$verify$"""
    yield (f"INSERT INTO kg.manifest (table_name,sqlite_sha256,row_count,rows_sha256) "
           f"SELECT table_name,'{digest}',row_count,rows_sha256 FROM ({verify(db)}) AS v")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify', action='store_true', help='emit read-only row digest comparison')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    digest = snapshot_hash()
    with closing(load()) as db:
        if args.verify:
            print(verify(db) + ';')
            return
        print('BEGIN;')
        for statement in schema():
            print(statement + ';')
        for table in TABLES:
            for statement in batches(db, table):
                print(statement + ';')
        for statement in finish(db, digest):
            print(statement + ';')
        print('COMMIT;')


if __name__ == '__main__':
    main()
