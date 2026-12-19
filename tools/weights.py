"""Study 140. Matched stroke groups, tablet outlines and the Trench I weights."""
import argparse
import csv
import io
import re
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import combinations
from pathlib import Path

from boundaries import GOOD, STUDIES, read
from street import STROKES, line

OUT = STUDIES / '140-weights'
SHORT = {f'00{i}' for i in range(1, 7)}
ROUND = 'rectangular-round'
PLAIN = 'rectangular'
RULE = {ROUND: 2, PLAIN: 3, 'prism': 4}


def manual(name):
    with (OUT / (name + '.csv')).open() as fp:
        return list(csv.DictReader(fp))


def turn(q):
    return min(q, q[::-1])


def slot(q, wide):
    values = tuple(x for x in q if x in STROKES or (wide and x in SHORT))
    pattern = tuple(('T' if x in STROKES else 'S') if x in values else x for x in q)
    return (turn(pattern) if wide else pattern), values


def matches(fields, lines, wide=False):
    groups = defaultdict(lambda: defaultdict(list))
    for k, seq in lines.items():
        if len(seq) not in ((2, 3, 4) if wide else (2,)) or len(fields[k]) != len(seq):
            continue
        marked = sorted(slot(q, wide) for q in seq)
        patterns = tuple(q for q, _ in marked)
        if len(set(patterns)) != len(seq) or any(len(v) > 1 for _, v in marked):
            continue
        values = tuple(v[0] for _, v in marked if v)
        if len(values) != 2:
            continue
        a = fields[k][0]
        groups[a['site'], a['type'], patterns][values].append(a['cisi'])
    return groups


def changes(groups, run):
    for (site, medium, patterns), options in sorted(groups.items()):
        for (v, w) in combinations(sorted(options), 2):
            both = all(x != y for x, y in zip(v, w))
            result = 'one'
            if both:
                result = 'echo' if v[0] == v[1] and w[0] == w[1] else 'both'
            yield (run, site, medium, ' / '.join(map(line, patterns)), line(v), line(w),
                   ' '.join(options[v]), ' '.join(options[w]), result)


def short_field(q):
    if len(q) == 2 and '700' in q:
        for x in q:
            if x in STROKES:
                return int(x[-1])
    return 0


def family(q):
    for v in (q, q[::-1]):
        if v[:3] == ('400', '740', '032') or v[:2] == ('740', '032'):
            return 'start'
        if len(v) == 4 and v[:2] == ('740', '690') and v[2] in ('630', '636', '642') and v[3] == '240':
            return 'box'
    return 'other'


def objects(fields, lines):
    for k, seq in sorted(lines.items()):
        a = fields[k][0]
        if a['site'] != 'Harappa' or a['type'] not in ('TAB:I', 'TAB:B'):
            continue
        if len(seq) != 2 or len(fields[k]) != 2:
            continue
        which = [i for i, q in enumerate(seq) if short_field(q)]
        if len(which) != 1:
            continue
        i = which[0]
        other = seq[1-i]
        yield (k, a['cisi'], a['type'], a['condition'], a['preservation'], a['shape'],
               a['area-section'], family(other), short_field(seq[i]), line(seq[i]),
               line(other), line(turn(other)))


def by_shape(rows):
    for group in ('strict', 'merged', 'outside_box', 'fair_intact', 'outside_box_fair_intact'):
        for medium in ('TAB:I', 'TAB:B'):
            eligible = defaultdict(list)
            for k, _, m, grade, status, raw, area, group_id, count, _, _, other in rows:
                if m != medium or group_id == 'start':
                    continue
                if group.startswith('outside_box') and group_id == 'box':
                    continue
                if group.endswith('fair_intact') and (grade not in GOOD or status != 'complete'):
                    continue
                shape = ROUND if group != 'strict' and raw == 'rectangular-rounded' else raw
                if shape in RULE:
                    eligible[shape].append((other, count, RULE[shape]))
            for shape in [*RULE, 'combined']:
                sample = sum(eligible.values(), []) if shape == 'combined' else eligible[shape]
                for unit in ('keys', 'designs'):
                    triples = sample
                    if unit == 'designs':
                        triples = sorted(set(triples))
                    counts = Counter(n for _, n, _ in triples)
                    yield (group, medium, shape, unit, len(triples), *(counts[n] for n in range(1, 7)),
                           sum(n == guess for _, n, guess in triples), max(counts.values(), default=0))


def local(fields, cat, lines, trench, finds):
    for row in trench:
        k = int(row['key'])
        a = fields[k][0]
        if cat[k]['excavation'].strip() != row['field'] or cat[k]['cisi'].strip('<> ') != a['cisi']:
            raise ValueError(f'Check field number for {k}')
        counts = [short_field(q) for q in lines.get(k, []) if short_field(q)]
        score = counts[0] if len(counts) == 1 and len(lines[k]) == len(fields[k]) == 2 else ''
        cell = [v for v in finds if v['grid'] == row['grid']]
        both = [v for v in cell if int(v['inches']) == int(row['inches'])]
        yield (k, a['cisi'], row['field'], a['type'], a['room-grid'], a['depth'],
               row['grid'], row['inches'], row['layer'], score, ' '.join(v['field'] for v in cell),
               ' '.join(v['field'] for v in both), ' / '.join(v['text'] for v in fields[k]))


def benchmark(finds, reference):
    """Compare J576 against the measured table and all reported Trench I masses."""
    target = D(next(r['grams'] for r in finds if r['field'] == 'J576'))
    nearby = [D(v) for row in reference for v in row['near_g'].split()]
    total = sum(int(r['rows']) for r in reference)
    g = sum(int(r['group_g_rows']) for r in reference)
    trench = [D(r['grams']) for r in finds]
    for unit in map(D, ('13.70', '13.76', '13.60')):
        expected = 2 * unit
        error = abs(expected - target)
        for rule, band in [('as_close', error), ('one_percent', expected / 100)]:
            if expected - band < D('26.5') or expected + band > 28:
                raise ValueError('Transcribe the additional range of masses first')
            for pool, masses, size in [('table', nearby, total), ('G_rows', nearby, g),
                                       ('trench', trench, len(trench))]:
                hits = sorted(m for m in masses if abs(m - expected) <= band)
                yield (unit, expected, target, round(100 * (target / expected - 1), 3),
                       rule, band, pool, size, len(hits), ' '.join(map(str, hits)))


def local_tests(rows, finds):
    """Compare whole counts with all reported masses in the same cell."""
    for row in rows:
        if not row[9]:
            continue
        for obj in finds:
            if row[6] != obj['grid']:
                continue
            same = int(row[7]) == int(obj['inches'])
            n = row[9]
            mass = D(obj['grams'])
            expected = D('13.70') * n
            possible = row[8] in obj['stratum'].split('/')
            unambiguous = row[8] == obj['stratum']
            yield (row[1], row[6], n, obj['field'], mass, expected, int(same), int(possible),
                   int(unambiguous), int(abs(mass - expected) <= expected / 100))


def area_counts(rows):
    for group in ('merged', 'outside_box'):
        a = Counter()
        for k, _, medium, grade, status, raw, area, group_id, count, _, _, other in rows:
            if medium != 'TAB:I' or group_id == 'start' or (group == 'outside_box' and group_id == 'box'):
                continue
            shape = ROUND if raw == 'rectangular-rounded' else raw
            if shape in (ROUND, PLAIN):
                a[area[:1], shape, count] += 1
        for area, shape in sorted({(reg, s) for reg, s, n in a}):
            yield (group, area, shape, *(a[area, shape, i] for i in range(1, 7)))


def endings(clean):
    for site in ('Harappa', 'all'):
        subset = [q for q, k, s, m, grade in clean
                  if m == 'SEAL' and (site == 'all' or site == s) and q[-1] == '861']
        for name, seqs in [('fields', subset), ('lines', set(subset))]:
            yield site, name, len(seqs), sum(q[-2:] == ('002', '861') for q in seqs)


def tables(fields, cat, clean):
    lines = defaultdict(list)
    for q, k, *_ in clean:
        lines[k].append(q)
    sets, results = [], []
    for wide in (False, True):
        run = 'expanded' if wide else 'tall'
        grouped = matches(fields, lines, wide)
        for (s, m, pats), opts in sorted(grouped.items()):
            for code, ids in sorted(opts.items()):
                sets.append((run, s, m, ' / '.join(map(line, pats)), line(code), ' '.join(ids)))
        results.extend(changes(grouped, run))
    yield 'pairs', 'run site type templates counts labels', sets
    yield 'changes', 'run site type templates first second first_labels second_labels change', results
    rows = list(objects(fields, lines))
    yield 'objects', 'key cisi type grade status shape area family count short other canonical', rows
    yield 'shapes', 'sample type shape unit total one two three four five six predicted constant', by_shape(rows)
    finds = manual('finds')
    yield 'areas', 'sample area shape one two three four five six', area_counts(rows)
    trench = manual('trench')
    frame = {k for _, k, site, medium, _ in clean if site == 'Harappa' and medium == 'TAB'
             and re.search(r'Q3[01]/', fields[k][0]['room-grid'].replace(' ', ''))}
    # The sole additional comparison is the unicorn seal at J575's square and depth.
    if sorted(frame | {284}) != sorted(int(r['key']) for r in trench):
        raise ValueError('Recheck Area J object coverage')
    locations = list(local(fields, cat, lines, trench, finds))
    yield 'local', 'key cisi field type export_grid export_depth grid inches layer count cell exact text', locations
    yield 'comparisons', 'tablet grid count field grams expected depth layer_possible layer_clear fits', local_tests(
        locations, finds)
    yield 'benchmark', 'unit twice grams pct_error test tolerance sample n hits masses', benchmark(
        finds, manual('reference'))
    yield 'seal', 'site sample ending861 after002', endings(clean)


def main(folder, write):
    for name, header, rows in tables(*read(folder)):
        out = io.StringIO()
        writer = csv.writer(out, lineterminator='\n')
        writer.writerow(header.split())
        records = list(rows)
        writer.writerows(records)
        path = OUT / (name + '.csv')
        if write:
            path.write_bytes(out.getvalue().encode())
        if path.read_bytes() != out.getvalue().encode():
            raise ValueError(f'Mismatch in {path}')
        print(name, len(records))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    main(args.folder, args.write)
