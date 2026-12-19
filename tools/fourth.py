"""Study 136. Count printed rules on rods and compare two-sign ranges across sites."""
import argparse
import csv
import io
import re
from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path
from statistics import median

from boundaries import GOOD, STUDIES, read

OUT = STUDIES / '136-fourth'
FORKS = {'390', '405', '407'}
CONCORDANCE = {'1422', '1441', '2215', '2525', '4572', '8058'}


def manual(name):
    with (OUT / (name + '.csv')).open(encoding='utf8') as file:
        return list(csv.DictReader(file))


def rules(column, threshold):
    """Exclude two outlines. Count continuous dark runs in a printed section."""
    bands = sum(black for black, _ in groupby(g < threshold for g in column))
    if bands < 2:
        raise ValueError('Need both outlines')
    return bands - 2


def ends(values):
    """Positive values that would complete a consecutive run, with no ordering assumed."""
    if not values or len(values) != len(set(values)) or min(values) < 1:
        return []
    n = len(values)
    return [x for x in range(max(1, max(values) - n), min(values) + n + 1)
            if x not in values and max(values + [x]) - min(values + [x]) == n]


def samples():
    for row in manual('profiles'):
        column = [int(x) for x in row['greys'].split(',')]
        for threshold in [64, 128, 192]:
            yield row['plate_id'], int(row['tenths']), threshold, rules(column, threshold)


def rod_scores():
    counts = defaultdict(list)
    for tag, _, threshold, n in samples():
        counts[tag, threshold].append(n)
    for r in manual('rods'):
        tag = r['plate_id']
        circles = [int(i) for i in r['circles'].split()]
        options = ends(circles) if len(circles) == 3 else []
        for threshold in [64, 128, 192]:
            sample = counts[tag, threshold]
            if len(sample) != 7:
                raise ValueError(tag)
            n = median(sample)
            yield (tag, r['kind'], r['circles'], show(options), threshold, show(sample),
                   n, sample.count(n), int(n in options), int(n/2 in options))


def show(items):
    return ' '.join(str(x) for x in items)


def witness(fields, cat, clean):
    for q, k, site, med, grade in clean:
        if len(q) != 2 or not re.fullmatch('00[1-9]|03[1-9]|01[2-9]', q[1]):
            continue
        if med != 'SEAL' and not (med == 'TAB' and site == 'Harappa'):
            continue
        d = defaultdict(str, cat.get(k, {}))
        yield dict(key=k, cisi=fields[k][0]['cisi'], site=site, medium=med, grade=grade,
                   field=d['excavation'], m77=d['m77id'], first=q[0], second=q[1],
                   layout={'0': 'short', '3': 'tall', '1': 'stacked'}[q[1][1]],
                   total=int(q[1][-1]), direction=fields[k][0]['dir.'], other=d['text_code'])


def compare(rows, mode, quality, omit_site=None):
    """Count each distinct two-sign field once per medium, after the stated recoding."""
    seals, tablets = defaultdict(set), defaultdict(set)
    for r in rows:
        if r['layout'] == 'stacked' and mode != 'stacked':
            continue
        start = r['first']
        if mode == 'pooled' and start in FORKS:
            start = 'fork'
        end = r['second'] if mode == 'exact' else r['total']
        if r['medium'] == 'SEAL':
            if r['site'] not in {'Harappa', omit_site} and r['grade'] in GOOD:
                seals[start].add(end)
        elif r['site'] == 'Harappa' and (quality == 'all' or r['grade'] in GOOD):
            tablets[start].add(end)
    return dict(seals), dict(tablets)


def ranks(seals):
    counts = Counter(n for v in seals.values() for n in v)
    return sorted(counts, key=lambda x: (-counts[x], x))


def describe(values):
    return show(sorted(values))


def comparisons(rows):
    for mode in ['exact', 'height', 'pooled', 'stacked']:
        for quality in ['all', 'fair']:
            for omit in [None, 'Mohenjo-daro', 'Kalibangan']:
                source, target = compare(rows, mode, quality, omit)
                ranked = ranks(source)
                for sign in sorted(source.keys() | target.keys()):
                    a, b = source.get(sign, set()), target.get(sign, set())
                    guess = set(ranked[:len(a)])
                    others = [v for s, v in source.items() if len(v) == len(a) and s != sign]
                    yield (mode, quality, omit or '-', sign, describe(a), describe(b),
                           len(a), len(b), len(a & b), int(a == b), describe(guess),
                           len(guess & b), len(others), sum(v == b for v in others))


def fives(rows, cat, fields):
    matches = [r for r in rows if r['first'] in FORKS and r['total'] == 5]
    # Look in both orders and both exports, including other media and lower grades.
    pair = re.compile(r'\+(?:(?:390|405|407)-0[03]5|0[03]5-(?:390|405|407))\+')
    primary = {k for k, entries in fields.items() if any(pair.fullmatch(e['text']) for e in entries)}
    alternate = {k for k, d in cat.items() if pair.fullmatch(d['text_code'])}
    if primary != alternate or primary != {r['key'] for r in matches}:
        raise ValueError('Review fork and five outside the study selection')
    if {r['m77'] for r in matches if r['m77'] in CONCORDANCE} != CONCORDANCE:
        raise ValueError('Concordance match missing')
    for r in matches:
        d = cat[r['key']]
        yield (r['key'], r['cisi'], r['m77'], int(r['m77'] in CONCORDANCE),
               r['field'], d['type'], r['grade'], r['direction'], r['first'], r['second'],
               d['symbol'], d['area'], d['block'], d['house'], d['room'], d['depth'])


# Each endpoint links to a published view. Missing references trigger review.
VIEWS = {
    'H-2210': 'mk17', 'H-335': 'I228', 'H-1355': 't201', 'H-1996': 'mk14',
    'K-65': 'I311', 'M-179': 'I51', 'B-9': 'I345', 'K-50': 'I307', 'M-1742': 'dk',
    'M-1983': 'hr', 'M-404': 'I97', 'M-224': 'I56', 'K-19': 'I302', 'M-1920': 'p205',
}


def edges(rows):
    views = {r['id']: r['url'] for r in manual('sources')}
    links = {name: views[ref] for name, ref in VIEWS.items()}
    groups = defaultdict(set)
    for r in rows:
        if r['first'] not in FORKS or r['layout'] == 'stacked':
            continue
        if r['medium'] == 'SEAL' and (r['site'] == 'Harappa' or r['grade'] not in GOOD):
            continue
        groups[r['medium'], r['total']].add((r['key'], r['cisi'], r['first'], r['second']))
    for (medium, count), tablets in sorted(groups.items()):
        if medium != 'TAB':
            continue
        for k, a, x, y in sorted(tablets):
            for j, b, u, v in sorted(groups['SEAL', count]):
                yield (k, a, j, b, count, x, y, u, v, int(x == u), int(y == v),
                       int((x, y) == (u, v)), links[a], links[b])


def depths():
    rows = manual('stratum')
    for inches in (144, 65):
        for row in rows:
            other = int(row['inches'])
            yield (inches, row['item'], row['grid'], other, abs(other-inches),
                   int(122 < other <= 161), int(122 < inches <= 161))


def tables(fields, cat, clean):
    rows = list(witness(fields, cat, clean))
    header = 'key cisi site medium grade field m77 first second layout total direction other'
    yield 'objects', header, ([r[k] for k in header.split()] for r in rows)
    yield 'fives', ('key cisi m77 p353 field type grade direction first second motif '
                    'area block house room depth'), fives(rows, cat, fields)
    yield 'links', ('tablet_key tablet seal_key seal count tablet_fork tablet_strokes '
                    'seal_fork seal_strokes same_fork same_height exact tablet_url seal_url'), edges(rows)
    yield 'transfer', ('mode tablets omit sign seals harappa choices targets hits equal '
                       'baseline base_hits other_sets other_equal'), comparisons(rows)
    yield 'sections', 'plate_id tenths threshold lines', samples()
    yield 'test', ('plate_id kind circles allowed threshold readings median agree '
                   'individual half'), rod_scores()
    yield 'distance', 'bar_inches item grid inches gap_inches inside_V bar_inside_V', depths()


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
