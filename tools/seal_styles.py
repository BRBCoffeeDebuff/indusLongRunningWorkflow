"""Study 132. Do written signs follow independently classified unicorn carvings?"""
import argparse
import csv
import io
import random
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from boundaries import GOOD, STUDIES, read

OUT = STUDIES / '132-style'
N = 9999
SEED = 132
CARRY = {'154', '155', '156'}
STROKES = {'%03d' % n for n in (*range(1, 6), *range(11, 20), *range(31, 36))}
RESULTS = ('pair', 'any_sign', 'whole', 'animal')
UNLINKED = {'FMN3', 'BHR1'}


def group_rows():
    with (OUT / 'groups.csv').open() as f:
        for g in csv.DictReader(f):
            for code in g['members'].split():
                yield code, g['group'], g['tier'], False
            if g['extra_in_table']:
                yield g['extra_in_table'], g['group'], g['tier'], True


def aliases(c):
    ids = defaultdict(list)
    for k, z in c.items():
        label = z['cisi'].strip('< ').replace('-', '')
        if z['site'] == 'Dholavira' and z['excavation'] in ('346', '349'):
            label = 'DHR' + z['excavation']
        elif z['site'] == 'Gola Dhoro (Bagasra)':
            label = z['excavation'].replace(' ', '')
        if label:
            ids[label].append(k)
    return ids


def classify(fields, c, complete):
    labels = aliases(c)
    lines = defaultdict(list)
    for q, k, site, medium, grade in complete:
        if medium == 'SEAL':
            lines[k].append(q)
    for label, name, tier, extra in group_rows():
        row = dict(label=label, group=name, tier=tier, extra=int(extra), key='', site='',
                   grade='', motif='', style_code='', inscription='', why='', seq=())
        if label in UNLINKED:
            yield dict(row, why='unresolved number')
            continue
        k, = labels[label]
        z = c[k]
        row.update(key=k, site=z['site'], style_code=z['style_group'])
        if k not in fields:
            yield dict(row, why='no inscription row')
            continue
        rec = fields[k][0]
        assert z['site'].replace('Chanhujo-daro', 'Chanhu-daro') == rec['site']
        row['site'] = rec['site']
        if rec['cisi'] != '-':
            assert rec['cisi'].replace('-', '') == label
        assert rec['type'] == 'SEAL:S'
        row.update(grade=rec['condition'], motif=rec['symbol'],
                   inscription=' | '.join(r['text'] for r in fields[k]))
        if len(fields[k]) != 1 or len(lines[k]) != 1:
            yield dict(row, why='no single clean line')
        elif len(lines[k][0]) < 2:
            yield dict(row, why='one sign')
        else:
            yield dict(row, seq=lines[k][0], why='additional' if extra else 'included')


def canon(q):
    return min(q, q[::-1])


def chunks(q):
    return {canon(q[j:j+2]) for j in range(len(q)-1)}


def carrier(seq):
    return [(j, a, b) for j, (a, b) in enumerate(zip(seq, seq[1:]))
            if (a in CARRY and b in STROKES) or (b in CARRY and a in STROKES)]


def carriers(fields, c, clean, data):
    indexed = {r['key']: r['group'] for r in data if r['key'] and not r['extra']}
    for seq, k, site, medium, grade in clean:
        if medium != 'SEAL':
            continue
        r = fields[k][0]
        for j, a, b in carrier(seq):
            yield (k, r['cisi'], site, r['type'], grade, r['symbol'], indexed.get(k, ''),
                   len(seq), j+1, a if a in CARRY else b, b if a in CARRY else a,
                   ' '.join(seq), c[k]['text_code'] if k in c else '')


def compare(x, y):
    a, b = x['seq'], y['seq']
    return (int(bool(chunks(a) & chunks(b))), int(not set(a).isdisjoint(b)),
            int(canon(a) == canon(b)), int(':' in x['motif'] and x['motif'] == y['motif']))


def links(data):
    return [(i, j) for i, j in combinations(range(len(data)), 2)
            if data[i]['group'] == data[j]['group']]


def pair_rows(data):
    for i, j in links(data):
        x, y = data[i], data[j]
        common = chunks(x['seq']) & chunks(y['seq'])
        yield (x['group'], x['tier'], x['label'], y['label'], int(x['site'] != y['site']),
               *compare(x, y), ' | '.join(' '.join(q) for q in sorted(common)))


def by_group(data):
    groups = defaultdict(list)
    for row in data:
        groups[row['group']].append(row)
    for name, subset in groups.items():
        if len(subset) < 2:
            continue
        common = set.intersection(*(chunks(r['seq']) for r in subset))
        shared = set.intersection(*(set(r['seq']) for r in subset))
        pairs = list(pair_rows(subset))
        yield (name, subset[0]['tier'], len(subset), len(pairs), sum(p[5] for p in pairs),
               ' '.join(sorted(shared)), ' | '.join(' '.join(q) for q in sorted(common)))


def strata(data, length):
    groups = defaultdict(list)
    for i, x in enumerate(data):
        groups[x['site'], len(x['seq']) if length else None].append(i)
    return [v for v in groups.values() if len(v) > 1]


def permute(order, blocks, rng):
    for indices in blocks:
        shuffled = indices.copy()
        rng.shuffle(shuffled)
        for i, j in zip(indices, shuffled):
            order[i] = j


def variants(data, edges):
    yield 'all', edges
    yield 'I+II', [(i, j) for i, j in edges if data[i]['tier'] != 'III']
    yield 'I', [(i, j) for i, j in edges if data[i]['tier'] == 'I']
    yield 'between', [(i, j) for i, j in edges if data[i]['site'] != data[j]['site']]
    yield 'equal_group', edges


def simulate(data, length, run='base', n=N):
    """Shuffle whole seal records within strata. Score shared links jointly."""
    edges = links(data)
    blocks = strata(data, length)
    matrix = [[compare(a, b) for b in data] for a in data]
    order = list(range(len(data)))
    totals = Counter(data[i]['group'] for i, j in edges)
    scores = defaultdict(list)
    tests = list(variants(data, edges)) if run == 'base' else [('all', edges)]
    rng = random.Random(SEED)
    for rep in range(n+1):
        if rep:
            permute(order, blocks, rng)
        hits = {e: matrix[order[e[0]]][order[e[1]]] for e in edges}
        for label, pairs in tests:
            if label == 'equal_group':
                value = sum(hits[i, j][0]/totals[data[i]['group']] for i, j in pairs)
                scores[label, 'pair', len(totals)].append(round(value, 9))
            elif label == 'all' and run == 'base':
                for name, values in zip(RESULTS, zip(*hits.values())):
                    scores[label, name, len(edges)].append(sum(values))
            else:
                scores[label, 'pair', len(pairs)].append(sum(hits[e][0] for e in pairs))
    for (label, measure, units), (obs, *sim) in scores.items():
        exceed = sum(s >= obs for s in sim)
        yield (run, 'site_length' if length else 'site', label, measure, len(data), units,
               round(obs, 5), round(sum(sim)/n, 5), exceed, n, (1+exceed)/(1+n))


def bridges(fields, clean, base):
    """Exploratory search after observing M-96, M-97 and H-985.

    Require one line per seal and compare *whole* lines. Retain every
    short/long pair, marking missing tablet matches separately from mismatches.
    """
    style = {r['key']: r['group'] for r in base}
    short, extended = [], defaultdict(list)
    marks = defaultdict(list)
    tablets = defaultdict(list)
    for q, k, _, medium, _ in clean:
        if medium == 'SEAL' and len(fields[k]) == 1:
            if len(q) == 2:
                x, y = sorted(q)
                if '002' <= x <= '005' and y > '039':
                    short.append((k, y, x))
            elif len(q) > 2:
                for edge in {q[0], q[-1]}:
                    extended[edge].append((k, q))
        elif medium == 'TAB':
            if len(q) == 2:
                x, y = sorted(q)
                if '032' <= x <= '035' and y == '700':
                    marks[k].append(x)
            elif len(q) > 2:
                tablets[canon(q)].append(k)
    for k, edge, x in short:
        for l, q in extended[edge]:
            group = ''
            if k in style and l in style:
                group = 'same' if style[k] == style[l] else 'different'
            pair = (k, l, group, edge, x, ' '.join(q))
            hits = [(z, y) for z in tablets[canon(q)] for y in marks[z]]
            if hits:
                for z, y in hits:
                    yield (*pair, z, y, int(int(y) == int(x)+30))
            else:
                yield (*pair, '', '', '')


def tablet_lines(fields, clean):
    """All complete carrier fields and their full counterparts on seals."""
    seals = defaultdict(set)
    for q, k, _, m, _ in clean:
        if m == 'SEAL':
            seals[canon(q)].add(k)
    for q, k, site, m, grade in clean:
        if m == 'TAB' and not CARRY.isdisjoint(q):
            linked = sorted(seals[canon(q)])
            rec = fields[k][0]
            yield (k, rec['cisi'], site, rec['area-section'], rec['type'], grade, ' '.join(q),
                   ' | '.join(r['text'] for r in fields[k]), ' '.join(map(str, linked)),
                   ' '.join(fields[z][0]['cisi'] for z in linked))


def background(fields, clean):
    """Harappa comparison for the longer line on the two-field H-985."""
    all_lines = defaultdict(list)
    for q, k, site, m, _ in clean:
        if (site == 'Harappa' and m == 'TAB' and fields[k][0]['type'] == 'TAB:I'
                and len(fields[k]) == 2):
            all_lines[k].append(canon(q))
    for k, seqs in all_lines.items():
        if len(seqs) != 2:
            continue
        a, b = sorted(seqs, key=len)
        if len(a) == 2 and '032' <= a[0] <= '035' and a[1] == '700' and len(b) >= 3:
            yield (k, fields[k][0]['cisi'], a[0], ' '.join(b))


def impressions(fields, clean):
    """Complete TAG lines with their positions and comparable lines."""
    seals = defaultdict(set)
    tablets = defaultdict(set)
    for q, k, _, medium, _ in clean:
        if medium in ('SEAL', 'TAB'):
            pool = seals if medium == 'SEAL' else tablets
            pool[canon(q)].add(k)
    for q, k, site, m, grade in clean:
        if m == 'TAG':
            r = fields[k][0]
            yield (k, r['cisi'], site, r['type'], r['area-section'], r['block-house'],
                   r['room-grid'], r['depth'], r['phase'], grade, ' '.join(q),
                   ' '.join(map(str, sorted(seals[canon(q)]))),
                   ' '.join(map(str, sorted(tablets[canon(q)]))))


def experiments(base, extra, stable):
    yield from simulate(base, True)
    yield from simulate(base, False)
    yield from simulate([r for r in base if r['grade'] in GOOD], True, 'fair')
    counts = Counter((r['site'], canon(r['seq'])) for r in base)
    unique = [r for r in base if counts[r['site'], canon(r['seq'])] == 1]
    yield from simulate(unique, True, 'site_unique')
    yield from simulate(base+extra, True, 'M1711')
    yield from simulate(stable, True, 'agree')


def tables(fields, c, complete):
    data = list(classify(fields, c, complete))
    base = [r for r in data if r['why'] == 'included']
    extra = [r for r in data if r['why'] == 'additional']
    assert len({r['key'] for r in base}) == len(base)
    stable = [r for r in base if r['inscription'] == c[r['key']]['text_code']]
    names = 'label group tier extra key site grade motif style_code inscription why'
    yield 'members', names, (tuple(r[k] for k in names.split()) for r in data)
    yield 'carriers', 'key cisi site type grade animal group length position figure marks line alternate', carriers(
        fields, c, complete, data)
    yield 'pairs', 'group tier first second cross_site pair any_sign whole animal shared', pair_rows(base)
    yield 'shared', 'group tier seals pairs matching common_signs common_pairs', by_group(base)
    yield 'bridges', 'short longer style edge short_marks longer_line tablet tall_marks same_number', bridges(
        fields, complete, base)
    yield 'tablet', 'key cisi site area type grade line all_fields seal_keys seals', tablet_lines(
        fields, complete)
    yield 'background', 'key cisi marks longer_line', background(fields, complete)
    yield 'tags', 'key cisi site type area block_house room_grid depth phase grade line seals tablets', impressions(
        fields, complete)
    yield 'test', 'run match sample outcome seals_in_pool units observed expected ge simulations upper', experiments(
        base, extra, stable)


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
