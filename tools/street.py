"""Study 139. Two tablets from the habitation deposits beside NS2355."""
import argparse
import csv
import io
import re
from collections import defaultdict
from pathlib import Path

from boundaries import GOOD, STUDIES, read

OUT = STUDIES / '139-street'
PAIR = ('400', '740')
TWO = ('700', '032')
STROKES = {'031', '032', '033', '034', '035', '036'}
TAIL = ('335', '575', '413')
FAMILY = {497, 504, 548}
INVENTORY = {497, 504, 512, 548, 561, 635, 653, 677, 776, 790, 824, 867, 907, 916,
             928, 1184, 1206, 1207, 1236, 1610, 1666, 1689, 1694, 3713}


def line(q):
    return ' '.join(q)


def closed(a):
    # Boundary signs are present. Internal signs may still be unreadable.
    if re.fullmatch(r'\+\d{3}(-\d{3})*\+', a['text']):
        return tuple(a['text'][1:-1].split('-'))
    return ()


def paired(q):
    """End with adjacent ovals. Separate the coded, split and partial cases."""
    if not q:
        return ''
    if q[-1] in ('791', '792'):
        return q[-1]
    if q[-2:] == ('832', '832'):
        return 'split'
    if q[-2:] in (('832', '000'), ('000', '832')):
        return 'partial'
    return ''


def tablet(a):
    return a['site'] == 'Harappa' and a['type'] == 'TAB:B'


def inventory(fields, cat):
    for k in sorted(INVENTORY):
        rows, b = fields[k], cat[k]
        a = rows[0]
        if a['site'] != b['site'] or b['cisi'].strip('<> ') != a['cisi']:
            raise ValueError(f'Conflicting record {k}')
        yield (k, a['cisi'], b['excavation'], b['id_no'].strip(), a['area-section'], a['time'], b['phase'],
               a['material'], a['shape'], a['preservation'], a['condition'], a['symbol'],
               a['horizontal(mm)'], a['vertical(mm)'], ' / '.join(r['text'] for r in rows))


def profiles(fields):
    for k, rows in fields.items():
        if not tablet(rows[0]):
            continue
        for i, a in enumerate(rows):
            q = closed(a)
            if not q:
                continue
            companions = [b for j, b in enumerate(rows) if i != j]
            two = any(closed(b) in (TWO, TWO[::-1]) for b in companions)
            if (q[:2] == PAIR and two) or paired(q) or q[-3:] == TAIL:
                yield (k, a['cisi'], a['condition'], a['symbol'], int(two), int(q[:2] == PAIR),
                       paired(q), int(q[-3:] == TAIL), line(q), ' / '.join(b['text'] for b in companions))


def masks(fields, clean):
    """One vote per complete distinct line. Do not supply any restored codes."""
    sets = defaultdict(set)
    for q, k, site, m, grade in clean:
        if tablet(fields[k][0]):
            sets[q].add(k)
    for q, ids in sorted(sets.items()):
        if len(q) < 3:
            continue
        oval = paired(q)
        tests = {
            'prefix4': len(q) == 4 and q[:2] == PAIR,
            'prefix5': len(q) == 5 and q[:2] == PAIR,
            'paired': q[:2] == PAIR and ((len(q) == 4 and oval in ('791', '792'))
                                        or (len(q) == 5 and oval == 'split')),
            '792': q[:2] == PAIR and len(q) == 4 and oval == '792',
            '832': len(q) == 5 and q[:2] == PAIR and q[3] == '832',
            'six': len(q) == 6 and q[:2] == ('740', '033') and q[3:] == TAIL,
            'three_tail': len(q) >= 5 and q[-5] == '033' and q[-3:] == TAIL,
            'tail': len(q) >= 4 and q[-3:] == TAIL,
        }
        for name, take in tests.items():
            if take:
                yield name, q[-4] if name in ('tail', 'three_tail') else q[2], line(q), ' '.join(map(str, sorted(ids)))


def motifs(fields, clean):
    grouped = defaultdict(list)
    for q, k, site, m, grade in clean:
        if tablet(fields[k][0]):
            grouped[k].append(q)
    for k, lines in grouped.items():
        a = fields[k][0]
        whole = len(lines) == len(fields[k])
        if not whole:
            continue
        sequence = tuple(sorted(lines))
        yield (k, a['cisi'], a['condition'], a['symbol'], int(a['cross-section'] == 'triangular'),
               int(any('176' in q for q in sequence)),
               int(any(q[:3] == PAIR + ('176',) for q in sequence)),
               int(any(q[-3:] == PAIR + ('440',) for q in sequence)),
               ' / '.join(map(line, sequence)))


def samples(rows):
    # Do not substitute "no crocodilian" for a broad or missing image label.
    named = lambda r: r[3] not in ('', '-', 'None', 'Mult', 'Scene')
    for tag, keep in [('all', lambda r: True), ('named', named),
                      ('fair_named', lambda r: r[2] in GOOD and named(r)),
                      ('triangle', lambda r: bool(r[4])),
                      ('outside_family', lambda r: r[0] not in FAMILY and named(r)),
                      ('outside_138', lambda r: r[0] not in {776, 790, 907, 1207, 1610})]:
        use = [r for r in rows if keep(r)]
        for col, name in [(5, '176'), (6, '400_740_176'), (7, '400_740_440')]:
            for value in (1, 0):
                sub = [r for r in use if r[col] == value]
                hits = [r for r in sub if 'Gavi' in r[3]]
                yield (tag, name, value, len(sub), len(hits), len({r[-1] for r in sub}),
                       len({r[-1] for r in hits}), ' '.join(str(r[0]) for r in hits))


def predict(known, target, mode):
    """Predict the mark before the last three. All copies of target withheld."""
    if mode == 'context':
        choice = [q for q in known if q != target and len(q) >= 5 and q[-5] == target[-5] and q[-3:] == target[-3:]]
    elif mode == 'tail':
        choice = [q for q in known if q != target and len(q) >= 4 and q[-3:] == target[-3:]]
    else:
        raise ValueError(mode)
    guesses = sorted({q[-4] for q in choice})
    return len(choice), ' '.join(guesses), 'skip' if len(guesses) != 1 else 'hit' if guesses[0] == target[-4] else 'miss'


def checks(fields, clean):
    for sample in ('lines', 'reverse', 'fair'):
        known = {q for q, k, s, m, g in clean if tablet(fields[k][0]) and (sample != 'fair' or g in GOOD)}
        for q in sorted(known):
            if len(q) >= 5:
                for mode in ('tail', 'context'):
                    pool = known - {q[::-1]} if sample == 'reverse' else known
                    yield sample, mode, line(q), q[-4], *predict(pool, q, mode)


def measure(box):
    """Return approximate drawing width, oval spacing and a sensitivity range in mm."""
    units = float(box['mm']) / (int(box['stop']) - int(box['zero']))
    width = (int(box['right']) - int(box['left'])) * units
    centres = [sum(int(box[f'oval{j}_{edge}']) for edge in ('left', 'right')) / 2
               for j in (1, 2)]
    gap = (centres[1] - centres[0]) * units
    if not 0 < gap < width:
        raise ValueError('Bad horizontal measurements')
    return width, gap, gap - 0.02 * width, gap + 0.02 * width


def scale():
    with (OUT / 'boxes.csv').open() as file:
        for box in csv.DictReader(file):
            yield box['cisi'], *(f'{v:.2f}' for v in measure(box))


def companions(rows):
    """Test the two-stroke prediction outside the proposed H-1932 group."""
    for k, cisi, grade, *_, design in rows:
        parts = [tuple(q.split()) for q in design.split(' / ')]
        if k in FAMILY or len(parts) != 2:
            continue
        short = [i for i, q in enumerate(parts) if len(q) == 2 and '700' in q
                 and STROKES.intersection(q)]
        if len(short) == 1:
            i = short[0]
            mark = next(s for s in parts[i] if s != '700')
            other = parts[1 - i]
            yield (k, cisi, grade, int('176' in other), int(other[:3] == PAIR + ('176',)),
                   mark, line(other), design)


def echoes(rows):
    """Both lines have exactly one sign from the straight stroke series 031–036."""
    for key, cisi, grade, *_, design in rows:
        parts = [q.split() for q in design.split(' / ')]
        if len(parts) != 2:
            continue
        marks = [[s for s in q if s in STROKES] for q in parts]
        if all(len(s) == 1 for s in marks):
            yield (key, cisi, grade, int(grade in GOOD), int(parts[0] == parts[1]),
                   int(any(tuple(q[-3:]) == TAIL for q in parts)), marks[0][0],
                   marks[1][0], int(marks[0] == marks[1]), design)


def tables(fields, cat, clean):
    yield 'inventory', 'key cisi field record_no area csv_time js_phase raw_material shape preserved grade symbol width_mm height_mm raw_fields', inventory(fields, cat)
    yield 'comparisons', 'key cisi grade symbol two prefix ovals tail field other_fields', profiles(fields)
    yield 'candidates', 'test code line keys', masks(fields, clean)
    rows = list(motifs(fields, clean))
    yield 'scale', 'cisi width_mm spacing_mm low_mm high_mm', scale()
    yield 'companions', 'key cisi grade sign176 prefix176 mark other design', companions(rows)
    yield 'echoes', 'key cisi grade fair identical tail mark_a mark_b same design', echoes(rows)
    yield 'motifs', 'key cisi grade symbol triangular sign176 prefix176 end440 design', rows
    yield 'counts', 'sample pattern present keys gavi_keys designs gavi_designs hit_keys', samples(rows)
    yield 'checks', 'sample mode withheld actual donors candidates result', checks(fields, clean)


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
