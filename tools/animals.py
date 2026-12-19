"""Study 142. Count pictured bodies separately from catalogued signs."""
import argparse
import csv
import io
import re
from collections import defaultdict
from pathlib import Path

from boundaries import GOOD, STUDIES, read
from weights import objects

OUT = STUDIES / '142-animals'


def candidate(tag):
    return tag in {'Bull2', 'Gavi', 'Fish', 'Gaur'} or tag.startswith('Goat:')


def field137(fields):
    for k, rows in sorted(fields.items()):
        texts = [r['text'] for r in rows]
        if any('137' in re.findall(r'\d{3}', t) for t in texts):
            r = rows[0]
            yield (k, r['site'], r['cisi'], r['type'], r['shape'], r['symbol'],
                   r['condition'], int('+400-137+' in texts), ' / '.join(texts))


def inspect(rows, fields, notes):
    pending = {int(x['key']): x for x in notes}
    if len(pending) != len(notes):
        raise ValueError('Duplicate observation')
    for k, label, medium, grade, state, shape, area, _, n, marks, other, signature in rows:
        a = fields[k][0]
        tag = a['symbol']
        if not (candidate(tag) or tag == 'Bult'):
            continue
        note = pending.pop(k, {})
        status = note.get('assessment', 'unseen')
        if note and label != note['cisi']:
            raise ValueError(f'Wrong plate for {k}')
        body = note.get('bodies', '')
        if bool(body) != (status in {'clear', 'tentative'}):
            raise ValueError(f'Unexpected body count for {k}')
        fit = int(int(body) == n) if body else ''
        yield dict(key=k, cisi=label, medium=medium, grade=grade, state=state,
                   material=a['material'], shape=shape, area=area, symbol=tag,
                   short=marks, strokes=n, other=other, canonical=signature,
                   source=note.get('source', ''), assessment=status,
                   image=note.get('image', ''), bodies=body, equal=fit)
    if pending:
        raise ValueError(f'Outside selection: {sorted(pending)}')


def counts(audit):
    for which in ['clear', 'fair_intact', 'include_tentative']:
        seen = defaultdict(list)
        for r in audit:
            if r['assessment'] != 'clear' and not (
                    which == 'include_tentative' and r['assessment'] == 'tentative'):
                continue
            if which == 'fair_intact' and (
                    r['grade'] not in GOOD or r['state'] != 'complete'):
                continue
            key = (r['image'], r['medium'], r['canonical'], r['strokes'])
            seen[key].append(r)
        for key, group in sorted(seen.items()):
            if len({r['bodies'] for r in group}) != 1:
                raise ValueError('Inconsistent bodies in a design')
            yield (which, *key, group[0]['bodies'], group[0]['equal'],
                   ' '.join(r['cisi'] for r in group))


def matched(rows, fields):
    # Compare metadata only. A missing picture tag cannot certify an empty face.
    groups = defaultdict(lambda: defaultdict(list))
    for k, label, medium, _, _, shape, _, _, n, _, other, _ in rows:
        tag = fields[k][0]['symbol']
        if candidate(tag) or tag == 'None':
            groups[other][tag, medium, shape, n].append(label if label != '-' else f'key {k}')
    for other, options in sorted(groups.items()):
        for (tag, m, s, n), ids in sorted(options.items()):
            if tag == 'None':
                continue
            for (t, m2, s2, n2), controls in sorted(options.items()):
                if t == 'None':
                    yield (other, tag, ' '.join(ids), m, s, n, ' '.join(controls), m2, s2, n2,
                           n - n2, int(m == m2))


def tables(folder):
    fields, _, clean = read(folder)
    by_key = defaultdict(list)
    for q, k, *_ in clean:
        by_key[k].append(q)
    rows = list(objects(fields, by_key))
    with (OUT / 'observations.csv').open() as fp:
        audit = list(inspect(rows, fields, list(csv.DictReader(fp))))
    yield 'survey', ' '.join(audit[0]), (r.values() for r in audit)
    yield 'designs', 'sample picture medium canonical strokes bodies equal ids', counts(audit)
    yield 'pairs', ('other tag tagged type shape strokes untagged type2 shape2 strokes2 '
                    'difference same_technique'), matched(rows, fields)
    yield 'people', 'key site cisi type shape tag grade exact_pair fields', field137(fields)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    for name, header, rows in tables(args.folder):
        out = io.StringIO()
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(header.split())
        records = list(rows)
        writer.writerows(records)
        path = OUT / (name + '.csv')
        if args.write:
            path.write_bytes(out.getvalue().encode())
        if path.read_bytes() != out.getvalue().encode():
            raise ValueError(f'Mismatch in {path}')
        print(name, len(records))


if __name__ == '__main__':
    main()
