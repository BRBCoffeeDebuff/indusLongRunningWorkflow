"""Study 137. Compare raised pairs against aligned stacks in catalogue order."""
import argparse
import csv
import io
import re
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean
from math import comb
from fractions import Fraction

from boundaries import GOOD, STUDIES, read

OUT = STUDIES / '137-spacing'
FORK = {'390', '405', '407', '408'}
ROW = {'003', '004', '005'}
STACK = {'015', '016', '017'}
TALL = {'033', '034', '035'}
PLATES = ((1070, 1104), (1143, 1256), (4106, 4167))


def group(q, i):
    """i ends the group, with at least one code before and one after i."""
    if q[i] == '002' and i >= 2 and q[i - 2] in FORK:
        if q[i - 1] in ROW:
            return 'fork-row-pair'
        if q[i - 1] in STACK:
            return 'fork-stack-pair'
        if q[i - 1] in TALL:
            return 'fork-tall-pair'
    if q[i] in STACK and q[i - 1] in FORK:
        return 'fork-stack'
    if not FORK.isdisjoint(q):
        return None
    if q[i] == '002':
        if q[i - 1] in ROW:
            return 'other-row-pair'
        if int(q[i - 1]) >= 40:
            return 'pair'
    if q[i] in STACK:
        return 'stack'
    if q[i] in ROW:
        return 'row'
    return None


def examples(lines):
    for q in sorted(lines):
        for i in range(1, len(q) - 1):
            label = group(q, i)
            if label:
                yield q, i, label, q[i + 1], i + 2 == len(q)


def top_three(lines):
    counts = Counter(x for q, i, label, x, last in examples(lines) if label == 'pair')
    return sorted(counts, key=lambda x: (-counts[x], x))[:3]


def pool(clean, kind, omit=None):
    lines = defaultdict(set)
    for q, k, s, m, g in clean:
        if omit == s:
            continue
        if kind == 'seal' and (m != 'SEAL' or g not in GOOD):
            continue
        if kind == 'field' and m not in {'TAB', 'TAG'}:
            continue
        lines[q].add(k)
    return lines


def tally(clean):
    for omit in [None, 'Mohenjo-daro', 'Harappa']:
        targets = top_three(pool(clean, 'seal', omit))
        for kind in ['seal', 'field', 'all']:
            slots = list(examples(pool(clean, kind, omit)))
            for label in sorted({r[2] for r in slots}):
                for pos in ('either', 'end', 'internal'):
                    follows = Counter(x for _, _, l, x, last in slots
                                      if l == label and (pos == 'either' or last == (pos == 'end')))
                    yield (omit or '-', kind, label, pos, ' '.join(targets), sum(follows.values()),
                           sum(follows[x] for x in targets), follows['002'],
                           ' '.join(f'{x}={n}' for x, n in sorted(follows.items())))


def six(clean):
    for mode in ['all-seals', 'no-951', '390-only', 'no-951-390-only', 'all-media']:
        records = [r for r in clean if 'no-951' not in mode or r[1] != 951]
        targets = top_three(pool(records, 'seal'))
        lines = pool(records, 'all' if mode == 'all-media' else 'seal')
        for label, sign in [('fork-row-pair', '004'), ('fork-stack', '016')]:
            cases = []
            for q, i, group_name, x, last in examples(lines):
                if group_name != label:
                    continue
                j = i - int(sign == '004')
                if q[j] != sign or ('390-only' in mode and q[j - 1] != '390'):
                    continue
                cases.append((x in targets, last, x))
            for pos in ('either', 'end', 'internal'):
                sel = [t for t in cases if pos == 'either' or t[1] == (pos == 'end')]
                yield (mode, label, pos, len(sel), sum(t[0] for t in sel),
                       ' '.join(t[2] for t in sel))


def allocation(strata):
    """Exact right tail for row-pair hits conditional on margins in each stratum."""
    dist = {0: Fraction(1)}
    actual = 0
    for a, ha, b, hb in strata:
        n, h = a + b, ha + hb
        actual += ha
        nxt = defaultdict(Fraction)
        for r in range(max(0, h - b), min(a, h) + 1):
            prob = Fraction(comb(a, r) * comb(b, h - r), comb(n, h))
            for old, weight in dist.items():
                nxt[old + r] += weight * prob
        dist = nxt
    assert sum(dist.values()) == 1
    return sum(w for x, w in dist.items() if x >= actual)


def conditioned(clean):
    outcomes = {(mode, g, pos): (n, k) for mode, g, pos, n, k, _ in six(clean)}
    for mode in sorted({x[0] for x in outcomes}):
        strata = [outcomes[mode, 'fork-row-pair', p] + outcomes[mode, 'fork-stack', p]
                  for p in ('end', 'internal')]
        tail = allocation(strata)
        yield mode, *strata[0], *strata[1], str(tail), round(float(tail), 5)


def evidence(clean):
    targets = top_three(pool(clean, 'seal'))
    seals = pool(clean, 'seal')
    fields = pool(clean, 'field')
    all_lines = pool(clean, 'all')
    for q, i, label, x, last in examples(all_lines):
        yield (label, ' '.join(q), i + 1, x, int(last), int(x in targets),
               int(q in seals), int(q in fields), ' '.join(map(str, sorted(all_lines[q]))))


def pieces(clean, fields, cat):
    for q, k, s, m, g in clean:
        if m not in {'TAB', 'TAG', 'ROD', 'POT'}:
            continue
        for j in range(len(q) - 1):
            if q[j] in FORK and q[j + 1] in ROW | STACK | TALL:
                fork = j
            elif q[j + 1] in FORK and q[j] in ROW | STACK | TALL:
                fork = j + 1
            else:
                continue
            r = cat.get(k, {})
            if (r.get('cisi', '').strip('<> ') or '-') != fields[k][0]['cisi'] or r.get('site') != s:
                raise ValueError(f'Check object identity for key {k}')
            yield (k, fields[k][0]['cisi'], s, m, g, r.get('excavation', ''),
                   ' '.join(q), fork + 1, r.get('horizontal_mm', ''), r.get('vertical_mm', ''),
                   r.get('thickness_min_mm', ''))


def geometry(lo, hi):
    if len(lo) < 2 or not hi or min(lo + hi) < 0 or max(lo + hi) >= 340:
        raise ValueError('Invalid annotation')
    if any(row != sorted(set(row)) for row in (lo, hi)):
        raise ValueError('Expected increasing x positions')
    return mean(hi) - mean(lo), (max(lo) - min(lo)) / (len(lo) - 1)


def shifts(clean, fields, cat):
    sites = {}
    for q, k, s, m, g in clean:
        n = int(cat.get(k, {}).get('m77id') or 0)
        if (k, q) in {(1622, ('405', '004', '002', '861')), (3954, ('020',))}:
            sites[k] = (n or '-', fields[k][0]['cisi'], g, ' '.join(q))
        if m != 'SEAL' or not any(lo <= n <= hi for lo, hi in PLATES):
            continue
        if re.search(r'390 (?:00[345] 002|01[567])', ' '.join(q)):
            sites[k] = (n, fields[k][0]['cisi'], g, ' '.join(q))
    seen = set()
    with (OUT / 'centres.csv').open() as table:
        for r in csv.DictReader(table):
            k = int(r['key'])
            seen.add(k)
            lo, hi = (list(map(int, r[t].split())) for t in ('lower', 'upper'))
            delta, pitch = geometry(lo, hi)
            yield (k, *sites[k], r['comparison'], round(delta, 2), round(pitch, 2),
                   round(delta / pitch, 2), round((delta - 8) / pitch, 2),
                   round((delta + 8) / pitch, 2))
    if seen != sites.keys():
        raise ValueError(f'Plate coverage mismatch {seen ^ sites.keys()}')


def goblet(fields, cat):
    k = 3954
    a, b = fields[k][0], cat[k]
    yield k, a['cisi'], 'inscriptions', a['excavation-idno'], a['room-grid'], a['phase'], a['vertical(mm)'], a['text']
    yield k, b['cisi'].strip('<> '), 'texts', b['excavation'], b['room'], b['phase'], b['vertical_mm'], b['text_code']


def tables(fields, cat, clean):
    yield 'positions', 'group line ends_at next last hit seal field keys', evidence(clean)
    yield 'totals', 'omit sample group next_position targets positions hits next002 distribution', tally(clean)
    yield 'objects', 'key cisi site medium grade excavation line fork_at width_mm height_mm thickness_mm', pieces(clean, fields, cat)
    yield 'conditioned', ('sample end_pair_n end_pair_hits end_stack_n end_stack_hits '
                          'internal_pair_n internal_pair_hits internal_stack_n internal_stack_hits '
                          'fraction frequency'), conditioned(clean)
    yield 'six', 'sample group next_position positions hits followers', six(clean)
    yield 'goblet', 'key cisi export field_or_plate grid level height_mm code', goblet(fields, cat)
    yield 'offsets', 'key m77 cisi grade line comparison shift_px pitch_px shift_units minus8px plus8px', shifts(clean, fields, cat)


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
