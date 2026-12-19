"""Study 128. Rejoin Harappa field numbers and test counts on separate tablet fields."""
import argparse
import csv
import io
import re
from collections import defaultdict
from itertools import permutations
from math import dist
from pathlib import Path

from boundaries import GOOD, STUDIES, read

OUT = STUDIES / '128-fish'
FISH, CUP = '220', '700'
COUNTS = {f'0{h}{i}': str(i) for h in (0, 3) for i in range(1, 7)} | {'016': '6'}
UNKNOWNS = {'000', '999'}


def words(data):
    return ' '.join(map(str, data))


def joined(data):
    return words(sorted(set(data)))


def runs(text):
    for part in text.split('/'):
        yield re.findall(r'\d{3}', part)


def adjacent(text, sign, either=False):
    """Return stroke codes directly beside sign, keeping sign order by default."""
    found = set()
    for line in runs(text):
        for x, y in zip(line, line[1:]):
            if x == sign and y in COUNTS:
                found.add(y)
            if either and y == sign and x in COUNTS:
                found.add(x)
    return found


def subjects(texts, either):
    for text in texts:
        for line in runs(text):
            for x, y in zip(line, line[1:]):
                if y in COUNTS and x not in UNKNOWNS:
                    yield x
                if either and x in COUNTS and y not in UNKNOWNS:
                    yield y


def clean(row):
    marks = next(runs(row['text']))
    return (row['complete'] == 'Y' and re.fullmatch(r'\+\d{3}(-\d{3})*\+', row['text'])
            and UNKNOWNS.isdisjoint(marks))


def contrasts(fields):
    """Hold the outcome definition fixed when comparing fish to other signs."""
    for k, rows in fields.items():
        first = rows[0]
        if not first['type'].startswith('TAB'):
            continue
        for a, b in permutations(rows, 2):
            left, right = a['text'], b['text']
            outcomes = adjacent(right, CUP, True)
            if not outcomes:
                continue
            for sign in sorted(set(subjects([left], True)) | {FISH}):
                if sign not in left:
                    continue
                after = adjacent(left, sign)
                beside = adjacent(left, sign, True)
                for number in sorted(outcomes):
                    yield (k, first['cisi'], first['site'], first['condition'], sign, left, right,
                           joined(after), joined(beside), number, COUNTS[number],
                           int(bool(clean(a) and clean(b))), int(len(rows) == 2),
                           int(bool(clean(b) and len(next(runs(right))) == 2)))


def screens(rows):
    variants = {
        'after': lambda r: r[7],
        'beside': lambda r: r[8],
        'complete': lambda r: r[7] and r[11],
        'fair_plus': lambda r: r[7] and r[11] and r[3] in GOOD,
        'isolated_cup': lambda r: r[7] and r[13],
        'fish_without_following_marks': lambda r: r[4] == FISH and not r[7],
    }
    for name, keep in variants.items():
        selected = defaultdict(list)
        for r in rows:
            if keep(r):
                selected[r[4]].append(r)
        for sign, group in selected.items():
            pairs = {r[5:7] for r in group}
            three = {r[5:7] for r in group if r[10] == '3'}
            ids = {r[0] for r in group}
            yield (name, sign, len(ids), len(pairs), len(three), joined(r[10] for r in group),
                   joined(r[5] for r in group), joined(ids))


def matched(fields):
    """Within type and side of 700, count distinct comparable detected pairs."""
    groups = defaultdict(set)
    for k, rows in fields.items():
        medium = rows[0]['type']
        if not medium.startswith('TAB'):
            continue
        for a, b in permutations(rows, 2):
            x, y = a['text'], b['text']
            candidates = set(subjects([x], False))
            if not candidates:
                continue
            group = 'fish' if FISH in candidates else 'other'
            for side, codes in [('before', adjacent_reversed(y)), ('after', adjacent(y, CUP))]:
                for code in codes:
                    for quality in ('all', 'fair_plus'):
                        if quality == 'fair_plus' and not (clean(a) and clean(b) and a['condition'] in GOOD):
                            continue
                        groups[quality, medium, side, group].add((x, y, COUNTS[code]))
    for key, pairs in groups.items():
        yield (*key, len(pairs), *(sum(p[2] == str(i) for p in pairs) for i in range(1, 7)))


def adjacent_reversed(text):
    return {x for line in runs(text) for x, y in zip(line, line[1:]) if y == CUP and x in COUNTS}


def fish_fields(fields):
    for k, rr in fields.items():
        if not rr[0]['type'].startswith('TAB'):
            continue
        for j, row in enumerate(rr):
            a = row['text']
            if not adjacent(a, FISH, True):
                continue
            others = [v['text'] for i, v in enumerate(rr) if i != j]
            yield (k, row['cisi'], row['condition'], a, joined(adjacent(a, FISH)),
                   joined(adjacent(a, FISH, True)), ' | '.join(others),
                   joined(s for t in others for s in adjacent(t, CUP, True)))


def six(fields):
    """Look for a contiguous pair or a window containing all three candidate signs."""
    for k, rr in fields.items():
        for row in rr:
            for line in runs(row['text']):
                for i, s in enumerate(line):
                    if s != '016':
                        continue
                    windows = [line[j:j+3] for j in range(max(0, i-2), i+1) if j+3 <= len(line)]
                    targets = {'016', FISH}
                    tri = [words(w) for w in windows if targets <= set(w) and set(w) & {'382', '520'}]
                    yield (k, row['cisi'], row['type'], row['condition'], row['dir.'], words(line),
                           line[i-1] if i else '', line[i+1] if i+1 < len(line) else '', ' | '.join(tri))


def joins(fields, cat):
    """Never infer identity from a numeric key alone. Compare all shared keys."""
    for k in fields.keys() & cat.keys():
        a, b = fields[k][0], cat[k]
        x = a['cisi'].strip(' <>-')
        y = b['cisi'].strip(' <>-')
        e, d = a['excavation-idno'], b['excavation']
        e_norm, d_norm = (re.sub(r'\s+', '', t) for t in (e, d))
        flags = []
        if x and y and x != y:
            flags.append('label')
        if a['site'] != b['site']:
            flags.append('site')
        if a['type'] != b['type']:
            flags.append('type')
        if d.strip() and not e_norm.startswith(d_norm):
            flags.append('identifier')
        if b['text_code'] not in {r['text'] for r in fields[k]}:
            flags.append('field')
        yield (k, x, y, a['type'], b['type'], e, d, b['id_no'], ' | '.join(r['text'] for r in fields[k]),
               b['text_code'], words(flags))


def figure_ids(fields, cat):
    # Figure 12.4–8. Excavation unit is not an additional object.
    for fig, yr, accession, unit in [(4, '95', '2407', '5080-500'), (5, '94', '', '5356-82'),
                                     (6, '94', '', '5307-15'), (7, '95', '', '4724-51'),
                                     (8, '95', '2526', '4450-31')]:
        for tag, name in [('accession', accession), ('unit', unit)]:
            if not name:
                continue
            code = 'H' + yr + '-' + name
            first = [k for k, rr in fields.items() if rr[0]['site'] == 'Harappa' and
                     rr[0]['excavation-idno'].split('Figure')[0].strip() == code]
            second = [k for k, r in cat.items() if r['site'] == 'Harappa' and r['excavation'] == code]
            yield (fig, tag, code, joined(first), joined(r['text'] for k in first for r in fields[k]),
                   joined(second), joined(cat[k]['text_code'] for k in second))


def trims(fields, complete):
    """Recheck the Study 79 removal test. Do not remove an entire face."""
    lines = defaultdict(list)
    for q, k, site, medium, grade in complete:
        if fields[k][0]['type'] == 'TAB:B' and len(fields[k]) == 2:
            lines[k].append(q)
    for condition in ('all', 'fair_plus'):
        pairs = defaultdict(set)
        for k, both in lines.items():
            if len(both) == 2 and (condition == 'all' or fields[k][0]['condition'] in GOOD):
                pairs[tuple(sorted(both))].add(k)
        damaged = defaultdict(set)
        for k, rr in fields.items():
            if len(rr) != 2 or rr[0]['type'] != 'TAB:B':
                continue
            if condition == 'fair_plus' and rr[0]['condition'] not in GOOD:
                continue
            if any('/' in r['text'] for r in rr):
                continue
            # Ignore edge brackets but keep all recorded tokens, even unknowns.
            raw = tuple(sorted(tuple(next(runs(r['text']))) for r in rr))
            if not all(map(clean, rr)):
                damaged[raw].add(k)
        for (x, y), ids in pairs.items():
            if x == y:
                continue
            for side in ('start', 'end'):
                for n in range(1, min(len(x), len(y))):
                    u, v = (x[:n], y[:n]) if side == 'start' else (x[-n:], y[-n:])
                    if u != v:
                        break
                    a, b = (x[n:], y[n:]) if side == 'start' else (x[:-n], y[:-n])
                    partial = damaged.get(tuple(sorted((a, b))), set())
                    def witnesses(s, t):
                        return pairs.get(tuple(sorted((s, t))), set()) - ids
                    yield (condition, len(pairs), joined(ids), words(x), words(y), side, words(u),
                           words(a), words(b), joined(witnesses(a, b)), joined(witnesses(a, u)),
                           joined(witnesses(b, u)), joined(partial))


def length_table():
    with (OUT / 'points.csv').open() as stream:
        for row in csv.DictReader(stream):
            def point(name):
                x, y = row[name].split()
                return int(x), int(y)
            def mid(a, b):
                return tuple((x+y)/2 for x, y in zip(a, b))
            cup = dist(mid(point('l'), point('r')), point('base'))
            bars = [dist(point('top'+n), point('bottom'+n)) for n in '1234']
            avg = sum(bars)/4
            # A displacement of up to 3 px in any direction at each end.
            values = [cup, *bars, avg, avg/cup, (avg-6)/(cup+6), (avg+6)/(cup-6)]
            yield (row['object'], row['code'], *(f'{value:.3f}' for value in values))


def tables(fields, cat, complete):
    results = list(contrasts(fields))
    yield 'views', 'key cisi site grade sign companion cup after beside cup_code count complete two isolated', results
    yield 'comparison', 'filter sign keys pairs three_pairs counts companions ids', screens(results)
    yield 'fish', 'key cisi grade line after beside others cup_codes', fish_fields(fields)
    yield 'six', 'key cisi type grade direction line before after three_signs', six(fields)
    yield 'edges', 'sample total ids left right edge common a b ab ac bc incomplete_ab', trims(fields, complete)
    yield 'goblets', 'figure field id csv_keys csv_signs js_keys js_signs', figure_ids(fields, cat)
    yield 'matched', 'quality type strokes group pairs one two three four five six', matched(fields)
    audit = list(joins(fields, cat))
    keep = {499, 510, 627, 637, 654, 774, 686, 715, 625, 726, 601, 506, 508, 509, 173, 176, 318, 3950, 2639}
    keep.update(r[0] for r in results if r[4] == FISH)
    yield 'audit', 'key csv_label js_label csv_type js_type csv_field js_field js_ref csv_text js_text flags', (
        row for row in audit if 'label' in row[-1] or row[0] in keep)
    yield 'checks', 'test n', [('overlap', len(audit)), ('two_labels', sum(bool(r[1] and r[2]) for r in audit)),
                               ('different_labels', sum('label' in r[-1] for r in audit))]
    yield 'lengths', 'object code cup bar1 bar2 bar3 bar4 average relative low high', length_table()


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
