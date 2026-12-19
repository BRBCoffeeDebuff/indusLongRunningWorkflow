"""Study 144. Stroke spacing, inclination and shared excavation units at Harappa."""
import argparse
import csv
import io
import re
from collections import defaultdict
from itertools import combinations, product
from pathlib import Path
from statistics import median

from boundaries import STUDIES, read

OUT = STUDIES / '144-gaps'
PRISMS = STUDIES / '131-prisms'
FISH = STUDIES / '143-four'


def rows(file):
    with file.open() as fp:
        yield from csv.DictReader(fp)


def points(s):
    return tuple(map(int, s.split()))


def join(seq):
    return ' '.join(map(str, seq))


def gaps(xs):
    ds = tuple(b - a for a, b in zip(xs, xs[1:]))
    if len(ds) not in (2, 3) or min(ds) <= 0:
        raise ValueError(xs)
    return ds


def ratio(xs):
    ds = gaps(xs)
    return (len(ds) - 1) * max(ds) / (sum(ds) - max(ds))


def limits(xs, delta):
    # Re-select the largest gap in each allowed realization.
    values = [ratio(tuple(a + b for a, b in zip(xs, shifts)))
              for shifts in product(range(-delta, delta + 1), repeat=len(xs))]
    return round(min(values), 4), round(max(values), 4)


def spacing(xs):
    ds = gaps(xs)
    central = 2 * ds[1] / (ds[0] + ds[2]) if len(ds) == 3 else None
    return (join(ds), join(i + 1 for i, d in enumerate(ds) if d == max(ds)),
            round(ratio(xs), 4), round(central, 4) if central else '',
            *limits(xs, 1), *limits(xs, 2))


def spans(xs, row):
    return round((max(xs) - min(xs)) / (int(row['right']) - int(row['left'])), 4)


def measure(fields, texts, items):
    axes = {r['item']: r for r in rows(OUT / 'axes.csv')}
    if set(items) != set(axes):
        raise ValueError('Mismatched figure numbers')
    for fig, item in items.items():
        r = axes[fig]
        k = int(item['key'])
        if fields[k][0]['cisi'] != item['cisi'] or not fields[k][0]['excavation-idno'].startswith(item['field']):
            raise ValueError(item)
        for face, token in [('open', '700'), ('diamond', '861')]:
            line, = [q for q in texts[k] if q[0] == token]
            xs = points(r['x_' + face])
            quality = r['quality_' + face]
            if not xs and quality == 'omit':
                continue
            if (face, len(xs), line[-1]) not in [('open', 4, '034'), ('diamond', 3, '003')]:
                raise ValueError((item, face, line, xs))
            yield ('drawing', fig, item['cisi'], item['group'], item['location'], face,
                   join(line), quality, *spacing(xs), spans(xs, r) if face == 'open' else '')
    for r in rows(OUT / 'photos.csv'):
        name = r['image']
        yield ('photo', name, '', name[1:], '', 'open' if name[0] == 'G' else 'diamond',
               '', '', *spacing(points(r['centres'])), '')
    fish = {r['figure']: r for r in rows(FISH / 'objects.csv')}
    for r in rows(FISH / 'centres.csv'):
        obj = fish[r['figure']]
        yield ('fish', r['figure'], obj['cisi'], '', obj['deposit'], 'open',
               obj['lines'].split(' / ')[0], '', *spacing(points(r['centres'])), '')


def bands():
    for row in rows(OUT / 'ink.csv'):
        intervals = [tuple(map(int, x.split('-'))) for x in row['continuous_columns'].split()]
        widths = [b - a + 1 for a, b in intervals]
        yield (row['item'], row['face'], row['y0'], int(row['y1']) - int(row['y0']) + 1,
               len(widths), join(widths), sum(w >= 3 for w in widths))


def slant(top, base, height):
    u, v = gaps(top), gaps(base)
    left = u[0] - v[0]
    right = u[1] - v[1]
    diff = left - right
    # Coefficients of the three positions on each row are -1, 2, -1.
    return (join(u), join(v), round((u[0] + v[0])/(u[1] + v[1]), 4),
            round(left / height, 4), round(right / height, 4),
            round(diff / height, 4), round((diff - 8 * 2) / height, 4),
            round((diff + 8 * 2) / height, 4))


def traces(fields, texts):
    control_numbers = set(range(291, 316)) | set(range(899, 912)) | set(range(985, 992))
    expected = {}
    for k, lines in texts.items():
        rec = fields[k][0]
        name = rec['cisi']
        for q in lines:
            if '031 032' in join(q):
                expected[name, join(q)] = 'loops' if q[-1] == '171' else 'other'
            if (name.startswith('H-') and name[2:].isdigit() and rec['type'] == 'TAB:I'
                    and '033' in q and int(name[2:]) in control_numbers):
                expected[name, join(q)] = 'control'
    for r in rows(OUT / 'traces.csv'):
        name = r['cisi']
        line, = [q for n, q in expected if n == name and (
            name != 'H-911' or q.startswith('033') == (r['view'] == 'B'))]
        tag = expected.pop((name, line))
        if name == 'M-1822':
            tag = 'seal'
        a, b = points(r['x_top']), points(r['x_lower'])
        length = int(r['lower']) - int(r['top'])
        width = spans([(p + q) / 2 for p, q in zip(a, b)], r) if r['left'] else ''
        yield (name, r['view'], tag, line, *slant(a, b, length), width)
    if set(n for n, q in expected) != {'H-2192'}:
        raise ValueError(expected)


def assembly(first, second, index):
    """Require both lines to be different and neither already paired on a source."""
    return [(a, b, index[tuple(sorted((a, b)))])
            for a, b in product(sorted(first - second), sorted(second - first))
            if tuple(sorted((a, b))) in index]


def crosscheck(fields, texts, items, alternative):
    lots = {int(r['key']): r['lot'].split('-')[0] for r in items.values()}
    lots.update({int(r['key']): r['unit'].split('-')[0] for r in rows(FISH / 'objects.csv')
                 if r['trench'] == '11' and fields[int(r['key'])][0]['type'] == 'TAB:I'})
    readings = {k: set(qs) for k, qs in texts.items()
                if fields[k][0]['type'] == 'TAB:I' and fields[k][0]['site'] == 'Harappa' and qs}
    if alternative:
        readings[693].remove(('700', '033'))
        readings[693].add(('700', '034'))
    index = defaultdict(list)
    for k, lines in sorted(readings.items()):
        for pair in combinations(sorted(lines), 2):
            index[pair].append(fields[k][0]['cisi'])
    for a, b in combinations(sorted(lots.keys() & readings.keys()), 2):
        x, y = readings[a], readings[b]
        hits = assembly(x, y, index)
        yield ('four' if alternative else 'catalogue', a, b, fields[a][0]['cisi'],
               fields[b][0]['cisi'], lots[a], lots[b], int(lots[a] == lots[b]),
               len(x - y) * len(y - x), len(hits),
               ' / '.join(f'{join(u)} | {join(v)} = {join(keys)}' for u, v, keys in hits))


def candidates(measurements, angles):
    groups = {
        'four': [r[-1] for r in measurements if r[0] == 'drawing' and r[5] == 'open'],
        'three': [r[-1] for r in angles if r[-1]],
    }
    for row in rows(OUT / 'alternatives.csv'):
        xs = points(row['x'])
        width = spans(xs, row)
        for label, values in groups.items():
            yield (row['placement'], join(gaps(xs)), width, label, len(values), min(values),
                   round(median(values), 5), max(values), sum(x <= width for x in values))


def editions(fields, cat):
    """Retain slash-delimited and damaged lines for the edition comparison."""
    old = {r['text']: r for r in rows(OUT / 'concordance.csv')}
    seen = set()
    for key, records in sorted(fields.items()):
        ref = cat.get(key, {})
        number = ref.get('m77id', '')
        original = old.get(number, {})
        orders = set()
        texts = [r['text'] for r in records]
        for line in texts:
            orders.update(re.findall(r'031-032|032-031', line))
        if not (orders or original):
            continue
        if original:
            seen.add(number)
        first = records[0]
        yield (key, first['cisi'], first['site'], first['type'], ref.get('excavation', ''),
               number, original.get('page', ''), original.get('sign', ''),
               original.get('loops_next', ''), join(sorted(orders)),
               int(any('031-032-171' in s for s in texts)), ' | '.join(texts))
    if seen != set(old):
        raise ValueError('Unlinked concordance records')


def seal_rows(fields):
    for key, records in sorted(fields.items()):
        for r in records:
            value = r['text']
            if r['type'] != 'SEAL:S' or r['complete'] != 'Y':
                continue
            if not re.fullmatch(r'\+\d{3}(?:-\d{3})*/\d{3}(?:-\d{3})*\+', value):
                continue
            parts = value[1:-1].split('/')
            if {'000', '999'} & set(re.findall(r'\d{3}', value)):
                continue
            tall = [line for line in parts if re.fullmatch(r'03[1-6](?:-03[1-6])*', line)]
            yield (key, r['cisi'], r['site'], r['shape'], r['condition'], r['preservation'],
                   r['excavation-idno'], r['symbol'], value, join(tall), int('032-031' in parts))


def tables(folder):
    fields, cat, clean = read(folder)
    yield 'seals', 'key cisi site shape condition preservation excavation icon text tall target', seal_rows(fields)
    yield 'editions', ('key cisi site type excavation mahadevan page sign loops_next '
                       'split before_171 fields'), editions(fields, cat)
    texts = defaultdict(list)
    for q, k, *_ in clean:
        texts[k].append(q)
    items = {r['fig']: r for r in rows(PRISMS / 'layout.csv')}
    measurements = list(measure(fields, texts, items))
    angles = list(traces(fields, texts))
    yield 'spacing', ('source item cisi group location face field quality gaps widest ratio '
                      'central low1 high1 low2 high2 relative_span'), measurements
    yield 'bands', 'item face y0 height bands widths at_least_three_px', bands()
    yield 'slants', ('cisi view sample field upper_gaps lower_gaps middle_ratio first second '
                     'difference low2 high2 relative_span'), angles
    yield 'spans', 'placement gaps relative_span comparison n min median max at_or_below', candidates(measurements, angles)
    yield 'pairs', 'reading a b cisi_a cisi_b unit_a unit_b same candidates hits matches', (
        row for alt in (False, True) for row in crosscheck(fields, texts, items, alt))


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
