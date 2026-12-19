"""Study 131. Compare recovered sets, prism layouts and the edges of single faces."""
import argparse
import csv
import io
from collections import Counter, defaultdict
from pathlib import Path

from boundaries import STUDIES, read

OUT = STUDIES / '131-prisms'
# The field number 2355 has two catalogue entries. Keep the one with a CISI number.
GROUPS = {
    '8650c': [311, 1324, 1793, 4056], 'M10/20': [1836, 1333, 4077, 4073],
    'Area C room': [506, 508, 509], 'Area J room': [1719, 1735, 1736],
}
MARKS = {'032': 2, '033': 3, '034': 4, '004': 4}
AREAS = ['clump', 'near clump', 'scattered']


def outline_count(rows):
    counts = []
    for r in rows:
        tokens = r['text'].strip('+').split('-')
        if '700' in tokens:
            counts.extend(MARKS[x] for x in tokens if x in MARKS)
    count, = counts
    return count


def arrangement(side, feature):
    """Side of cuts with inner compartment at top or mouth open up."""
    if '?' in {side, feature}:
        return '?'
    if side not in ('L', 'R') or feature not in ('T', 'B', 'U', 'D'):
        raise ValueError((side, feature))
    return side if feature in ('T', 'U') else {'R': 'L', 'L': 'R'}[side]


def load_plate(fields):
    with (OUT / 'layout.csv').open() as fp:
        records = list(csv.DictReader(fp))
    assert [int(r['fig']) for r in records] == list(range(2, 24))
    assert len({r['key'] for r in records}) == len(records)
    assert sorted(r['lot'] for r in records if r['location'] == 'clump') == [
        f'8040-{i:02}' for i in range(1, 17)]
    for r in records:
        rows = fields[int(r['key'])]
        assert len(rows) == 3
        for x in rows:
            assert x['excavation-idno'].split('Figure')[0] == r['field']
            assert x['cisi'] == r['cisi'] and x['site'] == 'Harappa'
            assert x['type'] == 'TAB:I' and x['sides'] == '3'
        codes = [x['text'].strip('+').split('-') for x in rows]
        assert sorted(a for a, b in codes) in (['154', '700', '861'], ['156', '700', '861'])
        assert all(b == '003' for a, b in codes if a != '700')
        r['bearer'] = next(a for a, b in codes if a in ('154', '156'))
        r['count'] = outline_count(rows)
        four = [a for a, b in codes if MARKS.get(b) == 4]
        assert len(four) <= 1
        r['four'] = {'700': 'U', '861': 'D'}[four[0]] if four else 'absent'
        r['diamond'] = arrangement(r['diamond_cuts'], r['pocket'])
        r['vessel'] = arrangement(r['vessel_cuts'], r['opening'])
    return records


def lots(fields, records):
    assert outline_count(fields[260]) == outline_count(fields[1836])
    for label, keys in GROUPS.items():
        yield batch(fields, label, 'all', keys)
    for i, label in enumerate(('8040', 'plus nearby', 'series')):
        selected = [r for r in records if r['location'] in AREAS[:i+1]]
        for group in ['all', '1', '2', '3']:
            keys = [int(r['key']) for r in selected if group in ('all', r['group'])]
            yield batch(fields, label, group, keys)


def batch(fields, label, group, keys):
    marks = [outline_count(fields[k]) for k in keys]
    return (label, group, len(keys), marks.count(2), marks.count(3), marks.count(4),
            int(all(m == len(keys) for m in marks)), ' '.join(map(str, sorted(keys))))


def predict(data, held, variable):
    freq = Counter(r[variable] for r in data if r['group'] != held and r['shape'] != 'absent')
    if not freq or (len(freq) > 1 and len(set(freq.values())) == 1):
        return 'tie'
    return freq.most_common(1)[0][0]


def score(prediction, truth):
    if truth == 'absent':
        return 0
    return 0.5 if prediction == 'tie' else int(prediction == truth)


def trials(records, scope, variant, unclear):
    """One chance to locate four per prism. Fit on other engraving groups only."""
    data = []
    for r in records:
        if scope == 'clump' and r['location'] != 'clump':
            continue
        mid = r['middle'] if r['middle'] != '?' else unclear
        if mid == '?' or (variant == 'omit' and r['count'] != 4):
            continue
        shape = 'U' if variant == 'common' else r['four']
        row = 'absent' if shape == 'absent' else ('middle' if mid == shape else 'bottom')
        data.append(dict(r, mid=mid, row=row, shape=shape))
    for g in ('1', '2', '3'):
        row = predict(data, g, 'row')
        shape = predict(data, g, 'shape')
        held = [r for r in data if r['group'] == g]
        hits = [sum(score(p, r[v]) for r in held)
                for p, v in [(row, 'row'), (shape, 'shape')]]
        yield (scope, variant, unclear, g, len(held), sum(r['mid'] == 'U' for r in held),
               row, shape, *hits)


def transfer(fields, complete, exclude):
    """Leave out the 22. Preserve repeated faces and flag partially read companions."""
    by_key = defaultdict(list)
    for seq, k, site, medium, grade in complete:
        if k not in exclude and medium == 'TAB':
            by_key[k].append(seq)
    for k, rows in by_key.items():
        source = fields[k]
        x = source[0]
        n = len(source)
        if n not in (2, 3) or any(z['sides'] != str(n) for z in source):
            continue
        if x['type'] != 'TAB:I' or x['site'] != 'Harappa':
            continue
        marks = [MARKS[b] for q in rows if len(q) == 2 for a, b in (q, q[::-1])
                 if a == '700' and b in {'032', '033', '034'}]
        if not marks:
            continue
        section = x['cross-section']
        if section not in ('triangular', 'squarish', 'rectangular'):
            continue
        expected = 3 if section == 'triangular' else 4
        clean = int(len(rows) == n)
        normalized = ' | '.join(sorted(' '.join(min(q, q[::-1])) for q in rows)) if clean else ''
        yield (n, k, x['cisi'], x['shape'], section, clean, ' '.join(map(str, marks)),
               int(all(v == 4 for v in marks)), int(all(v == expected for v in marks)), normalized)


def sections(items):
    for n in (2, 3):
        for sides in (3, 4):
            sample = [r for r in items if r[0] == n and (r[4] == 'triangular') == (sides == 3)]
            full = [r for r in sample if r[5]]
            by_design = {r[-1]: r for r in full}
            for mode, subset in [('readable_pair', sample), ('intact_text', full),
                                 ('design', list(by_design.values()))]:
                yield (n, sides, mode, len(subset), sum(r[-3] for r in subset),
                       sum(r[-2] for r in subset))


def tables(fields, cat, complete):
    records = load_plate(fields)
    items = list(transfer(fields, complete, {int(r['key']) for r in records}))
    yield 'transfer', 'fields key cisi form section complete counts four section_match normalized_rows', items
    yield 'sections', 'fields edges subset n four section_match', sections(items)
    yield 'batches', 'set engraving_group pieces two three four matches_size keys', lots(fields, records)
    yield 'faces', 'fig cisi group location middle bearer vessel_count diamond_normalized vessel_normalized', (
        (int(r['fig']), r['cisi'], r['group'], r['location'], r['middle'], r['bearer'],
         r['count'], r['diamond'], r['vessel']) for r in records)
    yield 'choices', 'scope variant assume_middle_22 held_group n U_in_middle row_guess shape_guess row_hits shape_hits', (
        x for s in ('clump', 'series') for v in (('catalogue',) if s == 'clump' else ('catalogue', 'omit', 'common'))
        for u in ('?', 'D', 'U') for x in trials(records, s, v, u))
    yield 'side', 'scope feature left_raw right_raw left_normalized right_normalized unknown', (
        (s, key, sum(r[key+'_cuts'] == 'L' for r in group), sum(r[key+'_cuts'] == 'R' for r in group),
         *(sum(r[key] == a for r in group) for a in 'LR?'))
        for s, group in [('clump', [r for r in records if r['location'] == 'clump']), ('series', records)]
        for key in ('diamond', 'vessel'))
    yield 'compare', 'key cisi field direction fields texts_js', (
        (k, fields[k][0]['cisi'], fields[k][0]['excavation-idno'], fields[k][0]['dir.'],
         ' | '.join(x['text'] for x in fields[k]), cat[k]['text_code'])
        for k in (810, 1327, 1801, 1802, 1803, 260, 1836, 1374, 1377, 1378))


def run(folder, write=False):
    for name, header, rows in tables(*read(folder)):
        buf = io.StringIO()
        writer = csv.writer(buf, lineterminator='\n')
        writer.writerow(header.split())
        items = sorted(rows)
        writer.writerows(items)
        data = buf.getvalue().encode()
        path = OUT / (name + '.csv')
        if write:
            path.write_bytes(data)
        if path.read_bytes() != data:
            raise ValueError(f'Mismatch in {path}')
        print(name, len(items))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    run(args.folder, args.write)
