"""Study 130. Check a disputed caption, two possible readings and echoes across faces."""
import argparse
import csv
import io
import re
from collections import Counter, defaultdict
from math import comb, hypot
from pathlib import Path
from statistics import correlation

from boundaries import GOOD, STUDIES, read
from fish import runs, words
from icons import harappa, identified

OUT = STUDIES / '130-pots'
FAMILY = {311, 1324, 1793, 4056}
CUP, FISH = '700', '220'


def profiles():
    grids = defaultdict(list)
    with (OUT / 'profiles.csv').open() as f:
        rows = csv.reader(f)
        next(rows)
        for name, y, *values in rows:
            if int(y) != len(grids[name]) or len(values) != 32:
                raise ValueError('Unexpected row')
            grids[name].append(list(map(int, values)))
    if any(len(g) != 10 for g in grids.values()):
        raise ValueError('Ten bands required')
    return grids


def window(grid, dx=0, dy=0):
    return [grid[y+dy][x+dx] for y in range(1, 9) for x in range(2, 30)]


def comparisons(grids):
    """Shift a fixed-size window by at most 2 bins horizontally and 1 vertically."""
    for name, src in grids.items():
        if not name.startswith('Fig'):
            continue
        for dest, grid in grids.items():
            if dest.startswith('Fig'):
                continue
            a = window(src)
            fixed = correlation(a, window(grid))
            score, x, y = max((correlation(a, window(grid, i, j)), i, j)
                              for i in range(-2, 3) for j in range(-1, 2))
            yield name, dest, f'{fixed:.4f}', f'{score:.4f}', x, y


def position(letter, cell):
    if letter not in ('H', 'I') or not 1 <= cell <= 25:
        raise ValueError('Outside this part of line 12')
    return 5 * (letter == 'I') + (cell-1)//5, (cell-1) % 5


def distances():
    gx, gy = position('I', 19)
    for letter, sub in [('H', 21), ('I', 1)]:
        x, y = position(letter, sub)
        dx, dy = abs(gx-x), abs(gy-y)
        yield (f'{letter}12/{sub}', x, y, gx, gy,
               *(f'{hypot(max(dx+j, 0), max(dy+j, 0))*6.096:.1f}' for j in [-1, 0, 1]))


def parallels(fields, complete):
    """Keep independent objects when checking the two possible additions on J329."""
    for q, k, site, medium, grade in complete:
        if q[:2] != ('740', '032') or len(q) < 3:
            continue
        rr = fields[k]
        fish = rr[0]['shape'] == 'fish'
        end = any('368-817' in r['text'] for r in rr)
        yield (k, rr[0]['cisi'], site, medium, grade, int(fish), int(end), int(not (fish or end)),
               len(q), q[2], q[3] if len(q) > 3 else '', words(q))


def supports(records):
    for group, retain in [('all', lambda r: True), ('outside', lambda r: r[2] != 'Harappa'),
                          ('local_tablet', lambda r: r[2:4] == ('Harappa', 'TAB')),
                          ('length4', lambda r: r[8] == 4),
                          ('length4_fair', lambda r: r[8] == 4 and r[4] in GOOD)]:
        by_line = {r[-1]: r for r in records if r[7] and retain(r)}
        d = list(by_line.values())
        yield (group, len(d), sum(r[9] == '840' for r in d), sum(r[9] == '165' for r in d),
               sum(r[9:11] == ('840', '679') for r in d),
               words(sorted(r[10] or 'end' for r in d if r[9] == '840')))


def ledger(fields, cat):
    for k, a in cat.items():
        if a['site'] != 'Harappa' or not re.search(r'8650[a-z]', a['excavation']):
            continue
        rows = fields.get(k, [])
        name = a['cisi'].strip(' <>')
        if rows and name and rows[0]['cisi'] != name:
            raise ValueError(f'Catalogue name mismatch at {k}')
        if (a['excavation'] == '8650c') != (k in FAMILY):
            raise ValueError('Recheck 8650c')
        yield (k, name, a['excavation'], a['id_no'], a['m77id'], a['type'], a['symbol'],
               a['depth'], a['text_code'], ' | '.join(r['text'] for r in rows))


def neighbours(fields):
    targets = [('220', '700'), ('700', '220'), ('700', '004'), ('220', '004'),
               ('220', '416'), ('700', '032', '220')]
    for k, rr in fields.items():
        for row in rr:
            for j, line in enumerate(runs(row['text'])):
                for q in targets:
                    if any(tuple(line[i:i+len(q)]) == q for i in range(len(line)-len(q)+1)):
                        yield (words(q), k, row['cisi'], row['type'], row['condition'],
                               int(k in FAMILY), row['id'], j+1, row['text'])


def paired(fields, drop=(), split_picture=False):
    """One vote per distinct unordered pair, within technique, shorter field first."""
    groups = defaultdict(set)
    for k, rr in harappa(fields).items():
        d = identified(rr)
        if not d or k in drop:
            continue
        if split_picture and k == 485:
            a, b = sorted(d, key=len)
            if a != (CUP, '032', FISH):
                raise ValueError('Check H-1953')
            d = a[:-1], b
        a, b = sorted(d, key=len)
        if len(a) != len(b):
            groups[rr[0]['type'], a, b].add(k)
    return groups


def allocation(n, x, y):
    """Ways to place y long fields with fish among n pairs, x short fields with fish."""
    return Counter({j: comb(x, j)*comb(n-x, y-j)
                    for j in range(max(0, x+y-n), min(x, y)+1)})


def convolve(left, right):
    joint = Counter()
    for i, a in left.items():
        for j, b in right.items():
            joint[i+j] += a*b
    return joint


def evaluate(groups, controls):
    strata = defaultdict(list)
    for (medium, a, b), keys in groups.items():
        condition = medium if controls else 'any'
        strata[condition, len(a), len(b)].append((FISH in a, FISH in b))
    dist = {0: 1}
    observed = 0
    for (type_, short, long), pairs in sorted(strata.items()):
        n = len(pairs)
        x, y = map(sum, zip(*pairs))
        z = sum(i and j for i, j in pairs)
        observed += z
        if x and y:
            dist = convolve(dist, allocation(n, x, y))
            yield type_, short, long, n, x, y, z, '', ''
    yield ('total', '', '', len(groups), '', '', observed,
           sum(v for k, v in dist.items() if k >= observed), sum(dist.values()))


def variants(fields):
    for case, omit, remove in [('as_coded', set(), False), ('one_per_lot', FAMILY - {1793}, False),
                               ('outside_lot', FAMILY, False), ('picture', FAMILY - {1793}, True),
                               ('picture_outside', FAMILY, True)]:
        groups = paired(fields, omit, remove)
        for controls in [False, True]:
            for result in evaluate(groups, controls):
                yield case, int(controls), *result


def exchanges(fields, merge):
    """Hold one field fixed. The other field uses the same signs in a different order."""
    from itertools import combinations, permutations
    groups = defaultdict(lambda: defaultdict(set))
    for k, rr in harappa(fields).items():
        d = identified(rr)
        if d:
            if merge and k == 311:
                d = tuple(tuple('760' if x == '767' else x for x in q) for q in d)
            for a, b in set(permutations(d)):
                groups[a][b].add(k)
    for a, by_line in groups.items():
        for x, y in combinations(sorted(by_line), 2):
            if sorted(x) == sorted(y):
                yield (int(merge), words(a), words(x), words(y), int(x == y[::-1]),
                       words(sorted(by_line[x])), words(sorted(by_line[y])))


def tables(fields, cat, complete):
    yield 'similarity', 'figure reference fixed shifted dx dy', comparisons(profiles())
    yield 'distance', 'cell x y goblet_x goblet_y min_m centres_m max_m', distances()
    examples = list(parallels(fields, complete))
    yield 'parallels', 'key cisi site type grade shape_fish has_pair keep length third fourth signs', examples
    yield 'support', 'scope designs loops curl loops_then_679 next_after_loops', supports(examples)
    yield 'finds', 'key cisi excavation ref m77 type symbol depth js_field csv_fields', ledger(fields, cat)
    yield 'pairs', 'target key cisi type grade in_8650c field line text', neighbours(fields)
    yield 'swaps', 'merge_767 fixed before after reversal keys1 keys2', (
        r for setting in [False, True] for r in exchanges(fields, setting))
    yield 'echo', 'type short long fish_short fish_long keys', (
        (m, words(a), words(b), int(FISH in a), int(FISH in b), words(sorted(keys)))
        for (m, a, b), keys in paired(fields).items())
    yield 'test', 'variant match_type type short long n fish_short fish_long both hits ways', variants(fields)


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
