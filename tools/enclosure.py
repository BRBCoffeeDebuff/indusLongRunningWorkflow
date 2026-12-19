"""Study 126. Co-location of two different continuations after the peak sign."""
import argparse
import csv
import io
import re
from collections import defaultdict
from decimal import Decimal
from itertools import combinations, product
from pathlib import Path

from boundaries import GOOD, STUDIES, read

OUT = STUDIES / '126-enclosure'
PEAKS = {'460', '463'}
PARTNERS = {'510', '503'}
NORTH = 'G. (N)'
SOUTH = ('G. (S)', '10', 'I', '10')
DAMAGE = {'fragment', 'chipped', 'partly damaged', 'general erosion', 'slightly chipped'}


def parts(rows):
    return [tuple(re.findall(r'\d{3}', s)) for r in rows for s in r['text'].split('/')]


def start(rows):
    m = re.match(r'^\+(\d{3})-(\d{3})(?=[^0-9]|$)', rows[0]['text'])
    return ' '.join(m.groups()) if m and {'000', '999'}.isdisjoint(m.groups()) else ''


def adjacent(lines):
    return {(a, b) for q in lines for a, b in zip(q, q[1:])}


def locus(b):
    if b['depth'] and re.fullmatch(r'\d+[A-Z]?', b['block']) and b['room'].isdecimal():
        return tuple(b[n] for n in ('section', 'block', 'house', 'room'))


def late(b, phase):
    return b['section'] == NORTH and b['period'].strip() == 'Late' and b['phase'] == phase


def tally(keys, loc, levels, starts):
    pairs = same = near = repeats = shared = close = 0
    for i, j in combinations(keys, 2):
        pairs += 1
        hit = loc[i] == loc[j]
        within = hit and abs(levels[i] - levels[j]) <= Decimal('0.5')
        same += hit
        near += within
        if starts[i] and starts[i] == starts[j]:
            repeats += 1
            shared += hit
            close += within
    return len(keys), pairs, same, near, repeats, shared, close


def pools(ds, keys, fields, loc):
    square = {k for k in keys if ds[k]['type'] == 'SEAL:S'}
    bull = {k for k in keys if ds[k]['symbol'].split(':')[0] == 'Bull1'}
    damaged = {k for k in keys if ds[k]['artefact_preservation'] in DAMAGE}
    rim = {k for k in keys if fields[k][0]['text'].startswith('+740-')}
    for group, pool in [('all', keys), ('north_late_I', {k for k in keys if late(ds[k], 'I')})]:
        for name, filt in [('any', keys), ('house_given', {k for k in keys if loc[k][2]}),
                           ('square', square), ('bull1', bull), ('damaged', damaged),
                           ('rim', rim), ('square_bull1', square & bull),
                           ('square_bull1_damaged', square & bull & damaged),
                           ('square_bull1_damaged_rim', square & bull & damaged & rim)]:
            yield group, name, sorted(pool & filt)


def counts(clean):
    for medium in ('TAB', 'SEAL', 'POT'):
        for quality in ['all', 'fair_plus']:
            lines = [(q, k) for q, k, _, typ, grade in clean
                     if typ == medium and (quality == 'all' or grade in GOOD)]
            for name, first, second in [('angles_box', {'697'}, {'510'}),
                                         ('angles_wedge', {'697'}, {'722'}),
                                         ('peaks_box', PEAKS, {'510'}),
                                         ('peaks_wedge', PEAKS, {'503'})]:
                targets = set(product(first, second))
                matches = [(q, k) for q, k in lines if adjacent([q]) & targets]
                ids = sorted({k for q, k in matches})
                yield (medium, quality, name, len(lines), sum(bool(first.intersection(q)) for q, _ in lines),
                       len(matches), len(ids), len({q for q, _ in matches}), ' '.join(map(str, ids)))


def contrast(fields):
    """Match tablet fields with and without 400 in the presence of a count field."""
    designs = defaultdict(set)
    for k, rows in fields.items():
        if not rows[0]['type'].startswith('TAB'):
            continue
        for r in rows:
            count = re.fullmatch(r'\+700-(03[1-6])\+', r['text'])
            if count:
                for a in rows:
                    if a is r or not re.fullmatch(r'\+\d{3}(?:-\d{3})*\+', a['text']):
                        continue
                    q = tuple(a['text'][1:-1].split('-'))
                    if {'000', '999'}.isdisjoint(q):
                        designs[q].add((count[1], k, a['cisi'], a['condition']))
    for q in designs:
        prefix = ('400',) + q
        if prefix in designs:
            for code in (q, prefix):
                for item in designs[code]:
                    yield (' '.join(q), int(code == prefix), *item)


def tables(fields, cat, clean):
    ds = {k: b for k, b in cat.items() if b['area'] == 'DK' and b['section'].startswith('G')
          and fields.get(k) and fields[k][0]['type'].startswith('SEAL')}
    ids = {k: fields[k][0]['cisi'] for k in ds}
    loc = {k: locus(b) for k, b in ds.items()}
    levels = {k: Decimal(b['depth']) for k, b in ds.items() if loc[k]}
    starts = {k: start(fields[k]) for k in ds}
    tokens = {k: parts(fields[k]) for k in ds}
    peaks = {k for k in ds if any(PEAKS.intersection(q) for q in tokens[k])}
    eligible = set(levels)
    reduced = {k for k in eligible if loc[k] != SOUTH}
    head = 'key cisi field entry section block house room level_ft period phase type image preservation '
    register = []
    for k, b in ds.items():
        register.append((k, ids[k], b['excavation'], b['id_no'], b['section'], b['block'],
                         b['house'], b['room'], b['depth'], b['period'], b['phase'], b['type'],
                         b['symbol'], b['artefact_preservation'], int(k in eligible), int(k in reduced),
                         int(k in peaks), starts[k], ' | '.join(r['text'] for r in fields[k]), b['text_code']))
    yield 'seals', head + 'eligible retained peaks opening csv_fields js_first', register
    yield 'pairs', ('addresses group filter objects pairs same_locus within_half_ft '
                    'same_opening both both_within_half_ft'), (
        (sample, group, name, *tally(pool, loc, levels, starts))
        for sample, poolkeys in [('as_exported', eligible), ('omit_south_address', reduced)]
        for group, name, pool in pools(ds, poolkeys, fields, loc))
    ties = []
    for i, j in combinations(sorted(eligible), 2):
        common = starts[i] if starts[i] == starts[j] else ''
        if (i in peaks and j in peaks) or common:
            ties.append((ids[i], ids[j], int(i in peaks and j in peaks), common, int(loc[i] == loc[j]),
                         str(abs(levels[i] - levels[j])), int({i, j} <= reduced),
                         int(late(ds[i], 'I') and late(ds[j], 'I'))))
    yield 'ties', 'a b two_peak_texts shared_start same_locus level_gap_ft retained both_north_late_I', ties
    yield 'fields', 'medium quality pair fields fields_with_first hits objects unique_texts keys', counts(clean)

    # A broader check keeps incomplete or multi-line fields and either order.
    targets = set(product(PEAKS | {'697'}, PARTNERS | {'722'}))
    expanded = targets | {(b, a) for a, b in targets}
    tablets = {k: adjacent(parts(rr)) for k, rr in fields.items() if rr[0]['type'].startswith('TAB')}
    yield 'broad', 'first second tablet_keys hits keys', (
        (a, b, len(tablets), len(hits), ' '.join(map(str, hits))) for a, b in expanded
        for hits in [sorted(k for k, edges in tablets.items() if (a, b) in edges)])
    alternatives = []
    for phase, typ in [('I', 'SEAL:R'), ('II', 'SEAL:S')]:
        alternatives.append([k for k, b in ds.items() if late(b, phase) and b['type'] == typ])
    yield 'echoes', 'late_I_rect late_II_square has_032_002 has_503 actual', (
        (ids[i], ids[j], int(('032', '002') in adjacent(tokens[i])),
         int(any('503' in q for q in tokens[j])), int((i, j) == (2863, 3848)))
        for i, j in product(*alternatives) if i != j)
    yield 'contrasts', 'remainder initial_400 after_700 key cisi grade', contrast(fields)
    yield 'leaf', 'key cisi site type grade fields', (
        (k, rr[0]['cisi'], rr[0]['site'], rr[0]['type'], rr[0]['condition'],
         ' | '.join(r['text'] for r in rr)) for k, rr in fields.items() if any('382' in q for q in parts(rr)))


def run(folder, write=False):
    for name, header, records in tables(*read(folder)):
        buf = io.StringIO()
        writer = csv.writer(buf, lineterminator="\n")
        writer.writerow(header.split())
        data = sorted(records)
        writer.writerows(data)
        f = OUT / (name + ".csv")
        if write:
            f.write_bytes(buf.getvalue().encode())
        if f.read_bytes() != buf.getvalue().encode():
            raise ValueError(f"Mismatch in {f}")
        print(name, len(data))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    run(args.folder, args.write)
