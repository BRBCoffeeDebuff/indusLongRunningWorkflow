"""Compare a public release to PostgreSQL. Restore only to an isolated recovery database."""
import argparse
import hashlib
import sys
from contextlib import closing
from itertools import islice
from pathlib import Path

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


def batches(db, table, limit=400_000, skip=0):
    data, size = [], 0
    for row in islice(rows(db, table), skip, None):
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


def row_sql(table):
    attrs = ','.join(f'{c}::text' for c in ['source_row', *TABLES[table].split()])
    return f'array_to_json(ARRAY[{attrs}])::text'


def digest_sql(table):
    return (f"encode(sha256(convert_to(coalesce(string_agg({row_sql(table)} || chr(10), "
            "'' ORDER BY source_row), ''), 'UTF8')), 'hex')")


def checks(db):
    """Compare every field in source row order, including SQL nulls and repeated edges."""
    for table in TABLES:
        sha = hashlib.sha256()
        count = 0
        for row in rows(db, table):
            sha.update(row.encode() + b'\n')
            count += 1
        # array_to_json uses compact UTF-8 JSON just like encoded() on strings.
        yield f"""SELECT '{table}' AS table_name, count(*) AS row_count, {count} AS expected_count,
            {digest_sql(table)} AS rows_sha256,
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


def append(db, digest, previous):
    """Require an unchanged prefix in every table and a matching live source."""
    with closing(load(previous)) as old:
        previous_hash = hashlib.sha256(previous.read_bytes()).hexdigest()
        counts = {}
        for table in TABLES:
            query = f'SELECT rowid,* FROM {table} ORDER BY rowid'
            current = db.execute(query)
            count = 0
            for row in old.execute(query):
                if next(current, None) != row:
                    raise ValueError(f'Non-append change in {table} at source row {row[0]}')
                count += 1
            counts[table] = count
        yield 'LOCK TABLE kg.manifest, ' + ', '.join('kg.' + t for t in TABLES) + ' IN SHARE ROW EXCLUSIVE MODE'
        yield f"""DO $check$
BEGIN
    IF (SELECT count(*) FROM kg.manifest WHERE sqlite_sha256='{previous_hash}') <> {len(TABLES)}
       OR EXISTS (SELECT FROM ({verify(old)}) AS v WHERE matches IS NOT TRUE) THEN
        RAISE EXCEPTION 'Existing database differs from previous release';
    END IF;
END
$check$"""
    yield """CREATE TABLE IF NOT EXISTS kg.manifest_history
        (LIKE kg.manifest INCLUDING DEFAULTS, PRIMARY KEY (sqlite_sha256, table_name))"""
    yield 'INSERT INTO kg.manifest_history SELECT * FROM kg.manifest'
    for table in TABLES:
        yield from batches(db, table, skip=counts[table])
    check, record = finish(db, digest)
    yield check
    yield record + """ WHERE true ON CONFLICT (table_name) DO UPDATE SET
        sqlite_sha256 = EXCLUDED.sqlite_sha256, row_count = EXCLUDED.row_count,
        rows_sha256 = EXCLUDED.rows_sha256, loaded_at = EXCLUDED.loaded_at"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--restore', action='store_true', help='bootstrap an empty recovery database')
    mode.add_argument('--append-from', type=Path, help='previous .sqlite.gz for a strictly additive release')
    mode.add_argument('--verify', action='store_true', help='emit read-only row digest comparison')
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding='utf-8')
    digest = snapshot_hash()
    with closing(load()) as db:
        if not (args.restore or args.append_from):
            print(verify(db) + ';')
            return
        print('BEGIN;')
        print("""DO $guard$
BEGIN
    IF current_database()='indus_kg' THEN
        RAISE EXCEPTION 'The canonical name indus_kg is reserved. Use a separate recovery database.';
    END IF;
END
$guard$;""")
        if args.append_from:
            for statement in append(db, digest, args.append_from):
                print(statement + ';')
            print('COMMIT;')
            return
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
