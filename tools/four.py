"""Study 143. Compare split stroke runs, report cross-references and excavation units."""
import argparse
import csv
import io
import re
from collections import Counter, defaultdict
from itertools import combinations
from math import comb
from pathlib import Path

from boundaries import GOOD, STUDIES, read
from weights import turn

OUT = STUDIES / '143-four'


def join(seq):
    return ' '.join(map(str, seq))


def runs(q, prefix):
    bars = {prefix + str(i): i for i in range(1, 7)}
    for i, x in enumerate(q):
        if x not in bars or (i and q[i - 1] in bars):
            continue
        j = i + 1
        while j < len(q) and q[j] in bars:
            j += 1
        ns = tuple(bars[b] for b in q[i:j])
        if len(ns) <= 2 and sum(ns) <= 6:
            yield q[:i] + ('*',) + q[j:], ns


def substitutions(fields, by_key, reverse):
    def orient(q):
        return turn(q) if reverse else q

    grouped = defaultdict(list)
    for k, lines in by_key.items():
        a = fields[k][0]
        for j, q in enumerate(lines):
            rest = None
            if len(fields[k]) == len(lines):
                rest = tuple(sorted(orient(b) for i, b in enumerate(lines) if i != j))
            for prefix in ('03', '00'):
                for mask, ns in runs(q, prefix):
                    idx = (prefix, a['site'], a['type'], orient(mask))
                    grouped[idx].append((k, ns, rest, a['shape'], a['cisi']))
    for (prefix, site, medium, mask), group in sorted(grouped.items()):
        for key, ns, other, shape, label in group:
            if len(ns) != 2:
                continue
            found = [x for x in group if len(x[1]) == 1 and x[0] != key]
            hist = Counter(x[1][0] for x in found)
            close = [x for x in found if other and x[2] == other]
            same = [x for x in close if x[3] == shape]
            yield ('either' if reverse else 'stored', 'tall' if prefix == '03' else 'short',
                   site, medium, key, label, join(mask), '+'.join(map(str, ns)), sum(ns),
                   ' / '.join(map(join, other)) if other is not None else '?', len(found),
                   *(hist[i] for i in range(1, 7)), hist[sum(ns)],
                   join(f'{x[4]}={x[1][0]}' for x in close), join(x[4] for x in same))


def link(fields):
    with (OUT / 'register.csv').open() as fp:
        register = list(csv.DictReader(fp))
    for row in register:
        acc = row['accession']
        via = acc if acc != 'H95-2526' else 'H95-4450-31'
        # H95-2517 has the figure number 26.04 attached without the word Figure.
        hits = [k for k, v in fields.items() if v[0]['site'] == 'Harappa'
                and re.match(re.escape(via) + r'(?:Figure|26[.]04$|$)', v[0]['excavation-idno'])]
        if len(hits) != 1:
            raise ValueError((acc, via, hits))
        k, = hits
        rr = fields[k]
        a = rr[0]
        yield dict(**row, lookup=via, key=k, cisi=a['cisi'], grade=a['condition'],
                   catalogue_material=a['material'], tag=a['symbol'],
                   lines=' / '.join(x['text'] for x in rr))


def local(records):
    for sample in ('dump', 'known_sign', 'fair', 'all_11'):
        bins = []
        objects = []
        seen = defaultdict(list)
        for r in records:
            if r['trench'] != '11' or (sample != 'all_11' and r['deposit'] != 'dump'):
                continue
            codes = set(re.findall(r'\d{3}', r['lines'])) - {'000', '999'}
            if (sample == 'known_sign' and not codes) or (sample == 'fair' and r['grade'] not in GOOD):
                continue
            for x in codes:
                seen[x].append(len(bins))
            bins.append(r['unit'].split('-')[0])
            objects.append(r['cisi'])
        for x, indices in sorted(seen.items()):
            if len(indices) not in (2, 3) and x != '137':
                continue
            occupancy = Counter(bins[i] for i in indices)
            repeats = join(sorted(b for b, count in occupancy.items() if count >= 2))
            hits = sum(len(set(c)) < len(c) for c in combinations(bins, len(indices)))
            yield (sample, x, len(bins), len(set(bins)), len(indices),
                   join(objects[i] for i in indices), repeats, hits, comb(len(bins), len(indices)))


def overlaps(q, r):
    for size in range(min(len(q), len(r)), 0, -1):
        for i in range(len(q) - size + 1):
            s = q[i:i+size]
            if any(r[j:j+size] in (s, s[::-1]) for j in range(len(r) - size + 1)):
                return s
    return ()


def parallels(records, by_key):
    candidates = {r['figure']: r for r in records}
    for a in ('10.05', '10.06', '10.07', '10.08'):
        for b in ('10.01', '10.02', '12.08'):
            m, n = candidates[a], candidates[b]
            # A damaged face contributes only its recorded surviving signs.
            target = next(tuple(re.findall(r'\d{3}', s)) for s in m['lines'].split(' / ') if '740' in s)
            shared = max((overlaps(target, q) for q in by_key[n['key']]), key=len, default=())
            yield (a, m['accession'], b, n['accession'], join(target), join(shared),
                   len(shared), len(shared) == len(target), b == '10.01' or
                   (b == '12.08') == (a == '10.05'))


def spacing():
    with (OUT / 'centres.csv').open() as fp:
        for row in csv.DictReader(fp):
            x = list(map(int, row['centres'].split()))
            gaps = [b - a for a, b in zip(x, x[1:])]
            if min(gaps) <= 0 or len(gaps) != 3:
                raise ValueError(x)
            d = max(gaps)
            # Axis errors up to two pixels imply gaps can change by up to four.
            yield (row['figure'], join(gaps), gaps.index(d) + 1,
                   round(2*d/(sum(gaps)-d), 2), round((d-4)/(sorted(gaps)[1]+4), 2))


def endings(fields, by_key):
    # Keep the visible terminal token. Enumerate all complete lines that could end there.
    for k, rows in sorted(by_key.items()):
        x = fields[k][0]
        if x['site'] != 'Harappa' or not x['type'].startswith('TAB:'):
            continue
        for i, q in enumerate(rows):
            if q[0] not in ('034', '137') and q[-1] not in ('034', '137'):
                continue
            paired = len(fields[k]) == len(rows) == 2
            other = rows[1-i] if paired else ()
            for token in sorted({'034', '137'} & {q[0], q[-1]}):
                target = '700' if token == '034' else '400'
                yield (token, k, x['cisi'], x['type'], x['shape'], x['condition'],
                       int(paired), int(q[-1] == token), join(q), join(other),
                       int(q in [(target, token), (token, target)]),
                       join(turn(q)) + (' / ' + join(turn(other)) if paired else ''), len(fields[k]))


def rates(rows):
    for token in ('034', '137'):
        for sample in ('paired', 'two_rows', 'fair', 'incised', 'other_incised', 'either', 'whole_line'):
            pool = [r for r in rows if r[0] == token and (r[6] or sample == 'whole_line'
                    or (sample == 'two_rows' and r[12] == 2))
                    and (r[7] or sample == 'either') and (sample != 'fair' or r[5] in GOOD)
                    and (sample not in ('incised', 'other_incised') or r[3] == 'TAB:I')
                    and (sample != 'other_incised' or r[1] != 642)]
            keys = {r[1] for r in pool}

            def design(row):
                return row[11] if sample != 'whole_line' else row[8]
            designs = {design(r) for r in pool}
            yield (token, sample, len(keys), len({r[1] for r in pool if r[10]}), len(designs),
                   len({design(r) for r in pool if r[10]}), join(r[2] for r in pool if not r[10]))


def tables(folder):
    fields, _, clean = read(folder)
    by_key = defaultdict(list)
    for q, k, *_ in clean:
        by_key[k].append(q)
    edges = list(endings(fields, by_key))
    yield 'endings', 'end key cisi type shape grade paired terminal field other predicted design field_count', edges
    yield 'rates', 'end sample records hits designs design_hits exceptions', rates(edges)
    records = list(link(fields))
    yield 'objects', ' '.join(records[0]), (x.values() for x in records)
    yield 'units', 'sample sign keys units occurrences cisi repeated_units draws_repeated draws', local(records)
    yield 'parallels', 'query accession other accession2 core shared length all_core printed', parallels(records, by_key)
    yield 'spacing', 'figure gaps widest_index widest_vs_other_mean min_largest_vs_next', spacing()
    yield 'runs', ('order kind site type key cisi mask split predicted other candidates '
                   'one two three four five six agree same_companion also_same_shape'), (
        r for reverse in (True, False) for r in substitutions(fields, by_key, reverse))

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
