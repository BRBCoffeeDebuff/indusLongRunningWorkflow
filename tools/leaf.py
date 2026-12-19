"""Study 127. Picture coverage, counts on two surfaces and candidate boundaries."""
import argparse
import csv
import hashlib
import io
import re
from collections import defaultdict
from itertools import permutations
from pathlib import Path
from xml.etree import ElementTree
from zipfile import ZipFile

from boundaries import GOOD, STUDIES, read

OUT = STUDIES / '127-leaf'
SOURCE = '856b3eff78ed982feb0c85837bc78a2212656d65a681330db0259c3a685f6d84'
SIGNS = {'leaf': {'382'}, 'peaks': {'460', '463'}, 'framed_person': {'097'}}
INDEX = 3715  # M-1431 prompted this test.
CODES = {f'0{height}{n}' for height in (0, 3) for n in range(1, 7)}


def words(items):
    return ' '.join(map(str, items))


def keys(items):
    return words(sorted(items))


def scene_index(source):
    """Return derived row references. An empty identifier continues a record."""
    if hashlib.sha256(source.read_bytes()).hexdigest() != SOURCE:
        raise ValueError("Unexpected S1 workbook checksum")
    with ZipFile(source) as z:
        ss = ElementTree.fromstring(z.read('xl/sharedStrings.xml'))
        strings = [''.join(t.itertext()) for t in ss]
        xml = ElementTree.fromstring(z.read('xl/worksheets/sheet1.xml'))
    result = defaultdict(lambda: [[], [], []])
    label = ''
    for row in xml.findall('.//{*}row'):
        n = int(row.get('r'))
        if not 6 <= n <= 2410:
            continue
        cols = {}
        for cell in row.findall('{*}c'):
            value = cell.findtext('{*}v')
            if value:
                cols[cell.get('r').rstrip('0123456789')] = (
                    strings[int(value)] if cell.get('t') == 's' else value)
        if 'A' in cols:
            label = re.sub(r'\s+', '', cols['A']).replace('–', '-')
        if not re.fullmatch('[A-Za-z]+-[0-9]+', label):
            continue
        desc = ' '.join(cols.get(s, '') for s in 'IJKLMNOPQRST').lower()
        for j, pat in enumerate(('[a-z]{2,}', 'tree|pipal', 'human on tree')):
            if re.search(pat, desc):
                result[label][j].append(n)
    return {a: tuple(map(words, value)) for a, value in result.items() if value[0]}


def tablet_rows(fields, scenes):
    for k, rr in fields.items():
        r = rr[0]
        if not r['type'].startswith('TAB'):
            continue
        seq = tuple(sorted(v['text'] for v in rr))
        marks = set(re.findall(r'\d{3}', ' '.join(seq)))
        yield (k, r['cisi'], r['site'], r['type'], r['material'], r['condition'], r['symbol'],
               ' | '.join(seq), *(int(bool(marks & target)) for target in SIGNS.values()),
               *scenes.get(r['cisi'], ('', '', '')))


def outcomes(rows):
    """Compare positive records to negatives inside the same material and class."""
    pool = [r for r in rows if r[0] != INDEX]
    for j, target in enumerate(SIGNS, 8):
        strata = {r[2:5] for r in pool if r[j]}
        for scope in ('all', 'matched'):
            for hit in (0, 1):
                group = [r for r in pool if r[j] == hit and (scope == 'all' or r[2:5] in strata)]
                for unit in ('record', 'design'):
                    uni = defaultdict(set)
                    for r in group:
                        key = r[0] if unit == 'record' else (*r[2:5], r[7])
                        flags = uni[key]
                        if r[6] in ('Phyt', 'Pipal', '-'):
                            flags.add(r[6])
                        if r[11]:
                            flags.add('described')
                            flags.add('tree' if r[12] else 'other')
                        if r[13]:
                            flags.add('human')
                    yield (target, scope, hit, unit, len(uni),
                           *(sum(k in flags for flags in uni.values()) for k in
                             ('Phyt', 'Pipal', '-', 'described', 'tree', 'human')),
                           sum({'tree', 'other'} <= v for v in uni.values()))


def count(q):
    return len(q) == 2 and q[0] == '700' and q[1] in CODES


def same_height_free(a, b):
    return a == b or (count(a) and count(b) and a[1][-1] == b[1][-1])


def records(clean):
    lookup = defaultdict(set)
    tabs = defaultdict(set)
    for q, k, site, medium, grade in clean:
        lookup[medium, q].add(k)
        if medium == 'TAB':
            tabs[k].add(q)
    pairs = defaultdict(set)
    for k, seqs in tabs.items():
        for x, y in permutations(seqs, 2):
            pairs[x, y].add(k)
    return lookup, pairs


def supports(x, y, lookup, pairs, omit):
    exact = pairs.get((x, y), set()) - omit
    either = set(exact)
    if count(x) or count(y):
        for (a, b), ids in pairs.items():
            if same_height_free(x, a) and same_height_free(y, b):
                either.update(ids - omit)
    return (lookup.get(('SEAL', x), set()) - omit, lookup.get(('TAB', y), set()) - omit,
            exact, either)


def cuts(clean):
    lookup, pairs = records(clean)
    for (medium, q), ids in lookup.items():
        if medium not in ('TAB', 'ROD') or len(q) != 4:
            continue
        for cut in (1, 2, 3):
            x, y = q[:cut], q[cut:]
            hits = supports(x, y, lookup, pairs, ids)
            yield (medium, words(q), keys(ids), cut, words(x), words(y), *map(keys, hits))


def edges(clean):
    lookup, pairs = records(clean)
    for (m, q), ids in lookup.items():
        if len(q) <= 2:
            continue
        for end, x, y in [('start', q[:2], q[2:]), ('end', q[-2:], q[:-2])]:
            if not count(x):
                continue
            others = set()
            for (a, b), matches in pairs.items():
                if b == y and count(a) and not same_height_free(x, a):
                    others.update(matches - ids)
            seal, _, exact, either = supports(y, x, lookup, pairs, ids)
            yield (m, words(q), keys(ids), end, words(y), x[1], keys(seal), keys(exact),
                   keys(either), keys(others))


def endings(fields, clean):
    """Only two recorded fields, both complete. Repetitions retain their key."""
    for grade, allowed in [('all', None), ('fair_plus', GOOD)]:
        tabs = defaultdict(list)
        for q, k, site, m, g in clean:
            if site == 'Harappa' and fields[k][0]['type'] == 'TAB:B' and len(fields[k]) == 2:
                if allowed is None or g in allowed:
                    tabs[k].append(q)
        groups = defaultdict(list)
        for k, lines in tabs.items():
            for x, y in permutations(lines, 2):
                if count(x) and not count(y):
                    groups[y[-1]].append((k, y, x[1]))
        for last, group in groups.items():
            forms = {line for k, line, code in group}
            numbers = {code[-1] for k, line, code in group}
            for k, y, code in group:
                yield (grade, last, len(forms), keys(numbers), k, fields[k][0]['cisi'], words(y), code)


def variants(clean):
    """Test M-478 with or without a kneeler, and both published counts on 1532."""
    lookup, pairs = records(clean)
    rod = ('151', '097', '700', '034')
    for code in ('034', '033'):
        q = rod[:3] + (code,)
        for cut in (1, 2, 3):
            hits = supports(q[:cut], q[cut:], lookup, pairs, lookup['ROD', rod])
            yield (words(q), cut, *map(keys, hits))
    ids = lookup['TAB', ('400', '097', '700', '004')]
    for code in ('004', '034'):
        for kneeler in ((), ('114',)):
            q = ('400', '097', '700', code) + kneeler
            for cut in range(1, len(q)):
                hits = supports(q[:cut], q[cut:], lookup, pairs, ids)
                yield (words(q), cut, *map(keys, hits))


def normalize_count_fields(clean):
    """Reorder isolated stroke + vessel fields only. Keep all longer lines intact."""
    return [(q[::-1] if count(q[::-1]) else q, k, site, m, grade)
            for q, k, site, m, grade in clean]


def tables(fields, cat, clean, scenes):
    yield 'endings', 'grade last distinct_lines observed_numbers key cisi other_line strokes', endings(fields, clean)
    normalized = normalize_count_fields(clean)
    yield 'reordered', 'grade last distinct_lines observed_numbers key cisi other_line strokes', endings(fields, normalized)
    yield 'variants', ('model cut seal_left tablet_right split_exact split_allow_height'), variants(clean)
    rows = list(tablet_rows(fields, scenes))
    yield 'pictures', ('key cisi site type material grade symbol fields leaf peaks framed_person '
                       'description_rows tree_rows human_on_tree_rows'), rows
    yield 'outcomes', ('group scope present unit n phyt pipal unlabelled described tree_or_pipal '
                       'human_on_tree mixed_s1'), outcomes(rows)
    comparisons = list(cuts(clean))
    yield 'cuts', ('medium line keys cut left right seal_left tablet_right split_exact '
                   'split_allow_height'), comparisons
    yield 'edges', ('medium line keys cup_position remainder strokes seal_remainder split_exact '
                    'split_allow_height split_other_number'), edges(clean)
    yield 'sensitivity', ('grade medium division lines seal_left tablet_right both_standalone '
                          'split_exact split_allow_height'), (
        (qual, m, i, len(p), sum(bool(v[6]) for v in p), sum(bool(v[7]) for v in p),
         sum(bool(v[6] and v[7]) for v in p), sum(bool(v[8]) for v in p), sum(bool(v[9]) for v in p))
        for qual, data in [('all', comparisons), ('fair_plus', list(cuts([r for r in clean if r[-1] in GOOD]))),
                           ('reordered', list(cuts(normalized)))]
        for m in ('TAB', 'ROD') for i in (1, 2, 3)
        for p in [[v for v in data if v[0] == m and v[3] == i]])
    selected = {int(s) for row in edges(clean) for j in (2, 6, 7, 8, 9) for s in row[j].split()}
    selected.update(k for k, rr in fields.items() if any('097' in r['text'] or '382' in r['text'] for r in rr))
    selected.add(2937)  # M-452, the other object from room 3
    selected.update(int(s) for row in comparisons if row[6] and row[7] for s in row[2].split())
    yield 'objects', ('key cisi site type material shape grade fields catalogue_first area section block '
                      'house room depth period phase excavation '
                      'entry m77 notes'), (
        (k, rr[0]['cisi'], rr[0]['site'], rr[0]['type'], rr[0]['material'], rr[0]['shape'],
         rr[0]['condition'], ' | '.join(r['text'] for r in rr),
         *(cat.get(k, {}).get(field, '') for field in ('text_code', 'area', 'section', 'block', 'house',
                                                     'room', 'depth', 'period', 'phase', 'excavation',
                                                     'id_no', 'm77id', 'notes')))
        for k, rr in fields.items() if k in selected)


def replay():
    with (OUT / 'pictures.csv').open() as f:
        return {r['cisi']: (r['description_rows'], r['tree_rows'], r['human_on_tree_rows'])
                for r in csv.DictReader(f) if r['description_rows']}


def run(folder, icons=None, write=False):
    if write and not icons:
        raise ValueError('Supply the S1 workbook with --icons to regenerate all tables')
    scenes = scene_index(icons) if icons else replay()
    if not icons:
        print('Using the committed S1 row references. Supply --icons to verify the join.')
    for name, header, rows in tables(*read(folder), scenes):
        buf = io.StringIO()
        writer = csv.writer(buf, lineterminator='\n')
        writer.writerow(header.split())
        data = sorted(rows)
        writer.writerows(data)
        path = OUT / (name + '.csv')
        if write:
            path.write_bytes(buf.getvalue().encode())
        if path.read_bytes() != buf.getvalue().encode():
            raise ValueError(f'Mismatch in {path}')
        print(name, len(data))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--icons', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    run(args.folder, args.icons, args.write)
