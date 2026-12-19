"""Study 141. Compare published weights with the 700 + stroke groups at Harappa."""
import argparse
import csv
import hashlib
import io
import re
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from decimal import Decimal as D
from itertools import combinations, product
from pathlib import Path

from boundaries import GOOD, STUDIES, read
from weights import objects

OUT = STUDIES / '141-measures'
DIGEST = '3f487e8c6e3abff347977bf8578810bc03f7f3cc7402485055dd1a8b8826ee68'
F = D('13.70')
COUNTS = range(1, 7)
TRENCHES = {'FTrench I', 'FTrench III', 'FTrench VI'}
SERIES = ('Vats', 'HARP', 'MD_Appendix_I', 'CD_Table_I', 'Lothal')


def fits(mass, target, pct=1):
    return abs(mass - target) * 100 <= target * pct


def inch(s):
    # The export gives decimal feet, usually to two places.
    if not re.fullmatch(r'-[0-9]+(?:\.[0-9]+)? ft', s):
        return None
    x = D(s[1:-3]) * 12
    return round(x) if abs(x - round(x)) <= D('0.06') else None


def local(fields, rows, finds):
    for k, label, typ, grade, status, shape, area, _, n, short, other, _ in rows:
        if area not in TRENCHES:
            continue
        a = fields[k][0]
        grid = a['room-grid'].lstrip('-')
        trench = area.split()[-1]
        depth = inch(a['depth'])
        note = ''
        if label == 'H-248':
            note = 'Field 12538 in Vats p100 vs 12588 in export'
        if label == 'H-893':
            depth, note = 201, '16 ft 9 in on p106 for field 12581'
        if label == 'H-323':
            depth, note = 188, '15 ft 8 in on p106 for field 10186'
        cell = [v for v in finds if grid and grid == v['grid'] and trench == v['trench']]
        same = [v for v in cell if depth is not None and depth == int(v['inches'])]
        yield (k, label, typ, grade, status, shape, n, short, other, trench, grid,
               a['depth'], depth, a['phase'].removeprefix('Stratum '),
               int(grade in GOOD and status == 'complete'), len(cell), len(same), note)


def compare(locations, finds):
    for row in locations:
        k, label, n, trench, grid, depth, layer = (row[i] for i in (0, 1, 6, 9, 10, 12, 13))
        for item in finds:
            if not grid or (trench, grid) != (item['trench'], item['grid']):
                continue
            g, target = D(item['grams']), n * F
            delta = None if depth is None else depth - int(item['inches'])
            yield (k, label, n, grid, layer, depth, item['field'], item['layer'], item['inches'],
                   delta, int(delta == 0), int(layer == item['layer']), item['state'], g,
                   target, round((g - target) * 100 / target, 3), int(fits(g, target)))


def tally(values):
    c = Counter(values)
    return sum(c.values()), *(c[n] for n in COUNTS)


def tablets(rows):
    for site in ('Harappa', 'Mound_F_I_III_VI'):
        for quality in ('all', 'fair_complete'):
            for medium in ('TAB:I', 'TAB:B', 'both'):
                seq = [(m, canonical, n) for k, _, m, grade, status, _, area, _, n, _, _, canonical in rows
                       if (m == medium or medium == 'both')
                       and (site == 'Harappa' or area in TRENCHES)
                       and (quality == 'all' or (grade in GOOD and status == 'complete'))]
                for unit, lines in [('keys', seq), ('designs', set(seq))]:
                    yield (site, quality, medium, unit, *tally(n for _, _, n in lines))


def groups(finds):
    # Subsets within one field number only. Do not infer which subset was used.
    by_number = defaultdict(list)
    for row in finds:
        by_number[row['field']].append(D(row['grams']))
    for field, masses in by_number.items():
        if len(masses) < 2:
            continue
        for size in range(1, len(masses) + 1):
            for ids in combinations(range(len(masses)), size):
                subset = [masses[i] for i in ids]
                total = sum(subset)
                yield (field, ' '.join(str(i + 1) for i in ids), ' '.join(map(str, subset)),
                       total, ' '.join(str(n) for n in COUNTS if fits(total, n * F)))


def source(book):
    if book.startswith('Harappa Archaeological'):
        return 'HARP'
    if book.startswith('Vats'):
        return 'Vats'
    if 'Further Excavations' in book:
        return 'MD_Table_X' if 'Table X.' in book else 'MD_Appendix_I'
    if book.startswith('Marshall'):
        return 'Marshall_HA' if 'Appendix II.' in book else 'Marshall_MD'
    if 'Chanhu-Daro' in book:
        return 'CD_Hall' if 'A.R. Hall' in book else 'CD_Table_I'
    if book.startswith('Rao'):
        return 'Lothal'
    raise ValueError(book)


def archive(raw):
    if hashlib.sha256(raw).hexdigest() != DIGEST:
        raise ValueError('Expected the pinned weights.xml file. See docs/methods.md.')
    parts = defaultdict(list)
    for e in ET.fromstring(raw).findall('weight'):
        parts[source(e.findtext('biblio'))].append(D(e.findtext('value')))
    return parts


def hist(masses, unit, pct):
    return tuple(sum(fits(g, n * unit, pct) for g in masses) for n in COUNTS)


def spectrum(parts):
    for name, sample in [('all_rows', list(parts)), ('selected', SERIES),
                         ('Harappa_recent_and_Vats', SERIES[:2]),
                         *[(s, [s]) for s in sorted(parts)]]:
        masses = [g for s in sample for g in parts[s]]
        for unit in (F, D('13.60'), D('13.76')):
            t = 3 * unit
            nearest = min(masses, key=lambda m: abs(m - t))
            for pct in (1, 2, 3, 5):
                yield (name, len(masses), unit, pct, *hist(masses, unit, pct),
                       nearest, round(100 * (nearest - t) / t, 3))


def scales(parts):
    selected = [g for s in SERIES for g in parts[s]]
    for code, value in zip('ABCDEFGH', '0.856 1.71 2.28 3.42 6.85 13.70 27.39 54.78'.split()):
        for pct in (1, 3, 5):
            yield (code, value, pct, len(selected), *hist(selected, D(value), pct))


def pairing(masses):
    small = [g for g in masses if D('11.4') <= g <= 15]
    large = [g for g in masses if D('25.05') <= g <= D('29.5')]
    for label, n, pairs in [('F+F', 2, combinations(small, 2)), ('F+G', 3, product(small, large)),
                            ('G+G', 4, combinations(large, 2))]:
        totals = [a + b for a, b in pairs]
        yield (label, len(small), len(large), n, F * n, len(totals),
               *(sum(fits(t, n * F, pct) for t in totals) for pct in (1, 2, 3, 5)))


def pair_runs(masses):
    # Compare against a run omitting the disputed 26.8 in Vats's G range.
    if masses.count(D('26.8')) != 1:
        raise ValueError('Check disputed G entry')
    for label, entries in [('xml', masses), ('omit26.8', [m for m in masses if m != D('26.8')])]:
        for row in pairing(entries):
            yield label, *row


def neighbours(fields, rows, key=1704):
    ref = next(r for r in rows if r[0] == key)
    for k, label, medium, _, _, shape, _, _, n, short, other, canonical in rows:
        if medium != ref[2] or (n, canonical) != (ref[8], ref[-1]):
            continue
        a = fields[k][0]
        yield (k, label, other, short, shape, a['material'], a['symbol'], a['horizontal(mm)'],
               a['vertical(mm)'], a['area-section'], a['room-grid'], a['depth'], a['phase'])


def tables(folder, xml):
    fields, _, clean = read(folder)
    by_key = defaultdict(list)
    for q, k, *_ in clean:
        by_key[k].append(q)
    rows = list(objects(fields, by_key))
    with (OUT / 'finds.csv').open() as fp:
        finds = list(csv.DictReader(fp))
    locations = list(local(fields, rows, finds))
    yield 'tablets', 'site quality medium unit total one two three four five six', tablets(rows)
    yield 'locations', ('key cisi type grade status shape count short other trench grid export_depth '
                        'inches layer fair_complete cell_rows depth_rows note'), locations
    header = ('key cisi count grid tablet_layer tablet_in field weight_layer weight_in '
              'tablet_deeper_in same_depth same_layer state grams expected error_pct fits_mass')
    yield 'comparisons', header, compare(locations, finds)
    yield 'subsets', 'field positions grams total matches', groups(finds)
    yield 'twins', 'key cisi other short shape material symbol mm_long mm_wide area grid depth layer', neighbours(fields, rows)
    if xml:
        parts = archive(xml.read_bytes())
        yield 'spectrum', 'series rows unit pct one two three four five six nearest_three error_pct', spectrum(parts)
        yield 'scales', 'class unit pct rows one two three four five six', scales(parts)
        yield 'pairs', 'sample ranges F_rows G_rows count target pairs pct1 pct2 pct3 pct5', pair_runs(parts['Vats'])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--xml', type=Path, help='also check the three external tables against weights.xml')
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    for name, header, rows in tables(args.folder, args.xml):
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
    if not args.xml:
        print('External tables skipped. Pass --xml PATH to include the weight compilation.')


if __name__ == '__main__':
    main()
