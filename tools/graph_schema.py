"""Check the public type registry or emit SQL for a new recovery database."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'graph/schema'
TABLES = ('entity_types', 'relation_types', 'modes', 'node_map', 'link_map')


def registry():
    data = {}
    for name in TABLES:
        with (ROOT / (name + '.csv')).open(encoding='utf-8', newline='') as f:
            fields, *rows = csv.reader(f)
        width = 3 if name == 'link_map' else 1
        if (len(set(tuple(r[:width]) for r in rows)) != len(rows)
                or any(len(r) != len(fields) or not all(r) for r in rows)):
            raise ValueError('Invalid or duplicate registry key in ' + name)
        data[name] = fields, rows
    return data


def vocabulary():
    data = registry()
    kinds, predicates, modes = [{k for k, _ in data[t][1]} for t in TABLES[:3]]
    nodes = dict(data['node_map'][1])
    links = data['link_map'][1]
    if (set(nodes.values()) - kinds or any(s not in kinds or d not in kinds or
            k not in predicates or m not in modes for _, s, d, k, m in links)):
        raise ValueError('Unknown vocabulary reference')
    return {'nodes': nodes, 'links': links}


def coverage(db):
    vocab = vocabulary()
    mapping = vocab['nodes']
    unknown = {k for k, in db.execute('SELECT DISTINCT kind FROM nodes')} - mapping.keys()
    if unknown:
        raise ValueError(f'Unmapped entities {sorted(unknown)}')
    rules = {(r, s, d) for r, s, d, _, _ in vocab['links']}
    seen = {(r, mapping[s], mapping[d]) for r, s, d in db.execute("""
        SELECT DISTINCT e.kind,s.kind,d.kind FROM edges e JOIN nodes s ON e.src=s.id
        JOIN nodes d ON e.dst=d.id""")}
    if seen - rules:
        raise ValueError(f'Unmapped relations {sorted(seen - rules)}')


def compact(row):
    return json.dumps(row, ensure_ascii=False, separators=(',', ':'))


def install():
    for section in (ROOT / 'structure.sql').read_text(encoding='utf-8').strip().split('\n\n'):
        yield section.removesuffix(';')
    for name, (fields, rows) in registry().items():
        columns = ','.join(fields)
        values = ','.join('v->>' + str(i) for i in range(len(fields)))
        payload = compact(rows).replace("'", "''")
        yield (f'INSERT INTO kg.{name} ({columns}) SELECT {values} '
               f"FROM json_array_elements('{payload}'::json) AS r(v)")


def verification():
    tests = []
    for name, (fields, rows) in registry().items():
        ordered = ','.join(f'{x} COLLATE "C"' for x in fields)
        columns = ','.join(fields)
        digest = hashlib.sha256(''.join(compact(r) + '\n' for r in sorted(rows)).encode()).hexdigest()
        tests.append(f"""SELECT '{name}' AS name, count(*) AS n,
            count(*)={len(rows)} AND encode(sha256(convert_to(string_agg(
            array_to_json(ARRAY[{columns}])::text || chr(10), '' ORDER BY {ordered}),
            'UTF8')),'hex')='{digest}' AS matches FROM kg.{name}""")
    return '\nUNION ALL\n'.join(tests)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--install-recovery', action='store_true',
                        help='DDL and registry insertions for an empty registry only')
    args = parser.parse_args()
    if args.install_recovery:
        print('BEGIN;')
        for statement in install():
            print(statement + ';')
        print('COMMIT;')
    else:
        print(verification() + ';')
        print('SELECT * FROM kg.unmapped_types;')
