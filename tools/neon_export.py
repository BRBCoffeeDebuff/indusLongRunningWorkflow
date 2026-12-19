"""Read-only Neon to SQLite release. Emit SQL or verify its unaligned psql output."""
import argparse
import hashlib
import json
import os
import sys
from contextlib import closing
from pathlib import Path

from knowledge_graph import empty_graph, load, write_or_check
from postgres_graph import TABLES, digest_sql, row_sql, rows, snapshot_hash

INTEGER_FIELDS = {('catalog', 'id'), ('catalog', 'legacy'), ('occurrence', 'record'),
                  ('occurrence', 'raw_pos'), ('occurrence', 'ordered_pos'), ('anchors', 'record')}


def last_row(db, table):
    return db.execute(f'SELECT coalesce(max(rowid),0) FROM {table}').fetchone()[0]


def queries(db):
    """Return one payload column per query. Only the six public tables are eligible."""
    yield """SELECT json_build_array('indus-export-v1',current_database(),
        current_setting('neon.branch_id',true),current_setting('transaction_read_only'),
        current_setting('transaction_isolation'))::text AS payload"""
    for table in TABLES:
        offset = last_row(db, table)
        yield f"""SELECT json_build_array('{table}',count(*),{digest_sql(table)},
            count(*) FILTER (WHERE source_row>{offset}))::text AS payload FROM kg.{table}"""
        yield f"""SELECT {row_sql(table)} AS payload FROM kg.{table}
            WHERE source_row>{offset} ORDER BY source_row"""
    yield "SELECT json_build_array('complete')::text AS payload"


def read_line(stream):
    line = next(stream, None)
    if line is None:
        raise ValueError('Truncated Neon export')
    record = json.loads(line)
    if not isinstance(record, list):
        raise ValueError('Expected an array in the Neon export')
    return record


def decode_row(table, record):
    source_row, *fields = record
    names = TABLES[table].split()
    if len(names) != len(fields) or not str(source_row).isdecimal():
        raise ValueError('Invalid row in ' + table)
    if table in ('nodes', 'edges'):
        # Object access is always resolved separately on the private branch.
        value = fields[-1].lower()
        if any(key in value for key in ('x-amz-signature', 'x-amz-credential', 'x-amz-security-token')):
            raise ValueError('Temporary storage credential in ' + table)
    return [int(source_row)] + [
        int(v) if (table, name) in INTEGER_FIELDS and v not in (None, '') else v
        for name, v in zip(names, fields, strict=True)
    ]


def receive(db, stream, branch):
    """Discard the staged copy on any failure. Never write to a live database."""
    if not branch or not branch.startswith('br-'):
        raise ValueError('Set INDUS_NEON_BRANCH_ID to the verified production branch ID')
    stream = iter(stream)
    if read_line(stream) != ['indus-export-v1', 'indus_kg', branch, 'on', 'repeatable read']:
        raise ValueError('Wrong Neon branch, database or transaction settings')
    with db:
        for table, names in TABLES.items():
            name, expected, digest, extra = read_line(stream)
            if name != table or not 0 <= extra <= expected:
                raise ValueError('Invalid summary for ' + table)
            columns = 'rowid,' + names.replace(' ', ',')
            sql = f"INSERT INTO {table} ({columns}) VALUES ({','.join('?' for _ in columns.split(','))})"
            previous = last_row(db, table)
            for _ in range(extra):
                record = decode_row(table, read_line(stream))
                if record[0] <= previous:
                    raise ValueError('Unordered or repeated source row in ' + table)
                previous = record[0]
                db.execute(sql, record)
            # Check the entire reconstructed table, including every locally cached row.
            sha = hashlib.sha256()
            count = 0
            for row in rows(db, table):
                sha.update(row.encode('utf-8') + b'\n')
                count += 1
            if count != expected or sha.hexdigest() != digest:
                raise ValueError(f'{table} differs from Neon. Review the differences using a full export.')
            print(f'Checked {table}: {count:,} rows ({extra:,} fetched)')
        if read_line(stream) != ['complete'] or next(stream, None) is not None:
            raise ValueError('Unexpected end of Neon export')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--sql', action='store_true', help='emit a read-only transaction for psql')
    mode.add_argument('--out', type=Path, help='read the result from stdin and stage a new release directory')
    parser.add_argument('--full', action='store_true', help='read all public rows without a local cache')
    args = parser.parse_args()
    if args.out and args.out.exists():
        parser.error('The staging directory must be new')
    if not args.full:
        snapshot_hash()
    with closing(empty_graph() if args.full else load()) as db:
        if args.sql:
            print('BEGIN ISOLATION LEVEL REPEATABLE READ READ ONLY;')
            for statement in queries(db):
                print(statement + ';')
            print('COMMIT;')
        else:
            sys.stdin.reconfigure(encoding='utf-8')
            receive(db, sys.stdin, os.environ.get('INDUS_NEON_BRANCH_ID'))
            write_or_check(db, args.out)


if __name__ == '__main__':
    main()
