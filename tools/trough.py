"""Study 138. Audit the 470a link, check scale and test the mark across media."""
import argparse
import csv
import io
from collections import defaultdict
from math import hypot
from pathlib import Path
from statistics import median

from boundaries import GOOD, STUDIES, read

OUT = STUDIES / '138-trough'
ENDING = ('400', '740', '440')


def register(fields, cat, keys=(2504, 3954, 5407, 1650, 1610)):
    # Include near misses so the catalogue join can be checked.
    for k in keys:
        r, a = fields[k][0], cat[k]
        label = a['cisi'].strip('<> ')
        same = bool(label and label == r['cisi'] and r['site'] == a['site'])
        yield (k, r['cisi'], r['site'], r['excavation-idno'], r['text'], r['complete'],
               label, a['site'], a['excavation'], a['text_code'], a['m77id'], int(same))


def ratios(fields):
    by_name = {v[0]['cisi']: v[0] for v in fields.values()}
    with (OUT / 'boxes.csv').open() as f:
        target, *refs = csv.DictReader(f)
    h = int(target['bottom']) - int(target['top'])
    # Independent hand picks on the 3000 px page, thus twice the scale of boxes.
    span = hypot(580 - 103, 63 - 182)
    rows = []
    for ref in refs:
        name = ref['object']
        obj = by_name[name]
        for axis, start, end in [('horizontal', 'left', 'right'), ('vertical', 'top', 'bottom')]:
            px = int(ref[end]) - int(ref[start])
            mm = float(obj[axis + '(mm)'])
            # Apparent pixels per mm of print, not per mm of fired clay.
            unit = px / (mm * int(ref['print_percent']) / 100)
            rows.append((name, axis, px, mm, unit))
    rows.append(('median', 'pooled', '', '', median(row[-1] for row in rows)))
    for name, axis, px, mm, unit in rows:
        yield (name, axis, px, mm, round(unit, 4),
               round(h / (unit * int(target['print_percent']) / 100), 2),
               round(span / (unit * 2 * 2), 2))


def face(q):
    if q[-3:] == ENDING:
        return 'ending'
    if '440' in q:
        return 'other440'
    if ('400', '740') in zip(q, q[1:]):
        return 'other400_740'
    return 'rest'


def group_rows(fields, clean):
    for q, k, site, medium, grade in clean:
        a = fields[k][0]
        if site == 'Harappa' and a['type'] == 'TAB:B':
            yield q, k, grade, a['symbol'], face(q)


def counts(rows):
    rows = list(rows)
    keys = {k for q, k, g, sym, tag in rows}
    missing = {k for q, k, g, sym, tag in rows if sym in ('', '-')}
    hits = [(q, k) for q, k, g, sym, tag in rows if 'Gavi' in sym]
    return (len(rows), len(keys), len(missing), len({k for q, k in hits}),
            len({r[0] for r in rows}), len({q for q, k in hits}))


def comparisons(rows):
    rows = list(rows)
    for sample in ('all', 'fair_or_better'):
        use = [r for r in rows if sample == 'all' or r[2] in GOOD]
        for name in ('ending', 'other440', 'other400_740', 'rest'):
            yield sample, name, *counts(r for r in use if r[-1] == name)


def alternatives(rows):
    # Check all three-sign endings shared between different complete fields.
    groups = defaultdict(list)
    for r in rows:
        if len(r[0]) >= 3:
            groups[r[0][-3:]].append(r)
    for line, group in sorted(groups.items()):
        stat = counts(group)
        if stat[4] >= 2:
            yield ' '.join(line), *stat, ' '.join(map(str, sorted({r[1] for r in group})))


def detail(fields, clean):
    for q, k, site, m, grade in clean:
        a = fields[k][0]
        if '440' in q or (a['type'] == 'POT:T:s' and site == 'Harappa'):
            yield (k, a['cisi'], site, a['area-section'], a['room-grid'], a['excavation-idno'],
                   a['time'], a['type'], grade, a['symbol'], ' '.join(q))


def transfer(clean):
    for shape in ('440', '416'):
        for medium in sorted({m for q, k, s, m, g in clean if shape in q}):
            found = [(q, k, g) for q, k, s, m, g in clean if shape in q and m == medium]
            yield (shape, medium, len(found), len({k for q, k, g in found}),
                   len({q for q, k, g in found}), sum(len(q) == 1 for q, k, g in found),
                   sum(len(q) == 1 and g in GOOD for q, k, g in found))


def tables(fields, cat, clean):
    rows = list(group_rows(fields, clean))
    hdr = 'fields keys unknown_keys gharial_keys lines gharial_lines'
    yield 'register', ('key csv_cisi csv_site csv_field csv_line complete js_cisi js_site '
                       'js_field js_line js_m77 site_and_cisi_match'), register(fields, cat)
    yield 'scale', 'object axis pixels catalog_mm print_px_per_mm vessel_mm edge_mm', ratios(fields)
    yield 'objects', 'key cisi site area grid raw_id time type grade motif line', detail(fields, clean)
    yield 'transfer', 'shape medium fields keys lines solo_fields solo_at_least_fair', transfer(clean)
    yield 'relief', 'key cisi grade motif group line', (
        (k, fields[k][0]['cisi'], g, motif, catg, ' '.join(q)) for q, k, g, motif, catg in rows)
    yield 'groups', 'sample group ' + hdr, comparisons(rows)
    yield 'endings', 'ending ' + hdr + ' ids', alternatives(rows)


def main(folder, write):
    for name, header, rows in tables(*read(folder)):
        out = io.StringIO()
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(header.split())
        data = list(rows)
        writer.writerows(data)
        path = OUT / (name + '.csv')
        if write:
            path.write_bytes(out.getvalue().encode())
        if path.read_bytes() != out.getvalue().encode():
            raise ValueError(f'Mismatch in {path}')
        print(name, len(data))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    main(args.folder, args.write)
