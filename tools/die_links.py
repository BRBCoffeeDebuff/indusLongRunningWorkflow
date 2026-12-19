"""Study 133. Does fitting the inscription also predict the animal?"""
import argparse
import csv
import io
import math
import random
from collections import defaultdict
from itertools import combinations
from pathlib import Path

from boundaries import GOOD, STUDIES, read

ROOT = STUDIES / '133-cords'
STROKES = ('t1', 'b1', 't2', 'b2', 't3', 'b3')
ANIMAL = ('horn', 'rump', 'rear', 'front')
CARRY = ('top', 'yoke', 'left', 'right')
FORK = ('top', 'join', 'base')


def input_rows(name):
    with (ROOT / f'{name}.csv').open() as stream:
        return list(csv.DictReader(stream))


def measurements(fields, name):
    for r in input_rows(name):
        k = int(r['key'])
        obj = fields[k][0]
        assert obj['cisi'] == r['object']
        assert obj['text'] == ('+390-003+' if name == 'fork' else '+156-003+')
        points = {s: complex(*map(float, v.split(':'))) for s, v in r.items() if ':' in v}
        yield r['view'], (points, float(obj['horizontal(mm)']) / int(r['span']))


def mean(zs):
    return sum(zs) / len(zs)


def fit(a, b, labels, fixed=None):
    """x -> c*x + d minimizes summed squared distances on paired points."""
    x = mean([a[p] for p in labels])
    y = mean([b[p] for p in labels])
    c = sum((a[p]-x).conjugate() * (b[p]-y) for p in labels)
    if fixed is None:
        c /= sum(abs(a[p]-x)**2 for p in labels)
    else:
        c *= fixed / abs(c)
    return c, y - c*x


def rms(distances):
    return math.sqrt(mean([d*d for d in distances]))


def project(first, second, marks, fixed=False):
    a, u = first
    b, v = second
    common = a.keys() & b.keys()
    selected = [p for p in marks if p in common]
    c, d = fit(a, b, selected, u/v if fixed else None)
    # Report errors in approximate millimetres on the second image.
    err = {p: abs(c*a[p]+d-b[p])*v for p in sorted(common)}
    return abs(c)*v/u, rms([err[p] for p in selected]), err


def report(data, first, second, figure):
    for model, marks in [('free', figure+STROKES), ('fixed', figure+STROKES),
                         ('figure', figure), ('strokes', STROKES)]:
        s, r, err = project(data[first], data[second], marks, model == 'fixed')
        held = [err[p] for p in ANIMAL if p in err]
        omitted = [err[p] for p in figure+STROKES if p in err and p not in marks]
        yield (first, second, model, len([p for p in marks if p in err]), round(s, 4),
               round(r, 4), round(rms(omitted), 4) if omitted else '', len(held),
               round(rms(held), 4) if held else '',
               *(round(err[p], 4) if p in err else '' for p in ANIMAL))


def cases(data):
    # Compare the two discs, all visually compatible and measurable seals,
    # a different animal, and views of the same object from other publications.
    for a, b in combinations(['M838', 'M919', 'M1779', 'L42', 'H499', 'd1', 'd2'], 2):
        yield a, b
    for disc in ['d1', 'd2']:
        yield 'H81', disc
    for legacy, new in [('old1', 'd1'), ('old2', 'd2'), ('old838', 'M838'), ('old919', 'M919')]:
        yield legacy, new
    yield 'old1', 'old2'


def header():
    return 'source target model fitted_points target_over_source fitted_rms held_text_rms animal_points animal_rms horn rump rear front'


def comparisons(data, fork):
    for first, second in cases(data):
        yield from report(data, first, second, CARRY)
    for first in ['M179', 'M1857']:
        yield from report(fork, first, 'cord', FORK)


CANDIDATES = ('M838', 'M919', 'M1779', 'H499', 'L42')
DISC = ('d1', 'd2')


def jiggle(record, radius, rng):
    """Independent uniform discs of the specified radius in approximate mm."""
    a, u = record
    out = {}
    for label, point in sorted(a.items()):
        angle = math.tau * rng.random()
        delta = math.sqrt(rng.random()) * radius / u
        out[label] = point + delta*complex(math.cos(angle), math.sin(angle))
    return out, u


def rank(data, target, members, marks=CARRY+STROKES, fixed=False):
    # Use the same points for every pair. The clipped seal lacks horn and rump.
    shared = set.intersection(*(set(data[x][0]) for x in (target, *members)))
    points = [p for p in marks if p in shared]
    checks = [p for p in ANIMAL if p in shared]
    scores = []
    for k in members:
        _, r, errors = project(data[k], data[target], points, fixed)
        scores.append((k, r, rms([errors[p] for p in checks])))
    return scores


def nearest(scores):
    return tuple(min(scores, key=lambda r: r[j])[0] for j in (1, 2))


def sensitivity(data, trials=2000):
    for target, alternate in (DISC, DISC[::-1]):
        for pool in ('full_animal', 'legs_only'):
            members = [k for k in CANDIDATES if pool == 'legs_only' or k != 'M1779'] + [alternate]
            for radius in (0, 0.25, 0.5):
                replicates = trials if radius else 1
                rng = random.Random(133)
                for fixed in [False, True]:
                    hits = [0, 0, 0]
                    for _ in range(replicates):
                        perturbed = {k: jiggle(data[k], radius, rng) for k in [*members, target]}
                        a, b = nearest(rank(perturbed, target, members, fixed=fixed))
                        hits[0] += a == alternate
                        hits[1] += b == alternate
                        hits[2] += a == b == alternate
                    yield target, pool, 'fixed' if fixed else 'free', radius, replicates, *hits


def recover(clean, quality=False, stamps=False):
    """Use every complete four-sign seal line to supply possible initial signs."""
    seals = defaultdict(lambda: defaultdict(set))
    held = defaultdict(set)
    for q, k, s, medium, grade in clean:
        if len(q) != 4 or (quality and grade not in GOOD):
            continue
        if medium == 'SEAL':
            if not stamps or k != 1387:  # H-368, cylindrical, uncertain starting point
                seals[q[1:]][q[0]].add(k)
        elif k != 1938:
            held[q].add(k)
    for q, keys in sorted(held.items()):
        choices = seals[q[1:]]
        status = 'no example'
        if len(choices) == 1:
            status = 'hit' if q[0] in choices else 'miss'
        if len(choices) > 1:
            status = 'tie'
        yield ('fair' if quality else 'all', 'omit_H368' if stamps else 'base',
               ' '.join(q), join(keys), ' '.join(sorted(choices)), status,
               join(k for keys in choices.values() for k in keys))


def join(keys):
    return ' '.join(map(str, sorted(keys)))


def pots(fields, clean):
    for q, k, site, m, g in clean:
        # Include longer lines that fit the surviving groups if more is lost.
        if m == 'SEAL' and q[-2:] == ('002', '861') and (
                len(q) == 4 or (len(q) > 4 and q[-3] == '003')):
            r = fields[k][0]
            yield (k, r['cisi'], site, g, r['symbol'], r['horizontal(mm)'], ' '.join(q))


def traces(clean):
    moments = defaultdict(list)
    for q, k, site, m, g in clean:
        if m == 'TAG':
            moments[site].append((q, k, g))
    for site, rows in sorted(moments.items()):
        for sample in ('all', 'fair'):
            pairs = [(q, k) for q, k, g in rows if sample == 'all' or g in GOOD]
            lines = {q for q, k in pairs}
            yield (site, sample, len(pairs), len({k for q, k in pairs}), len(lines),
                   sum('003' in q for q in lines), sum('003' in q for q, k in pairs),
                   join({k for q, k in pairs if '003' in q}))


def main(folder, write):
    fields, _, clean = read(folder)
    data = dict(measurements(fields, 'landmarks'))
    fork = dict(measurements(fields, 'fork'))
    for name, head, rows in tables(data, fork, fields, clean):
        buf = io.StringIO()
        writer = csv.writer(buf, lineterminator='\n')
        writer.writerow(head.split())
        items = list(rows)
        writer.writerows(items)
        payload = buf.getvalue().encode()
        path = ROOT / (name + '.csv')
        if write:
            path.write_bytes(payload)
        if path.read_bytes() != payload:
            raise ValueError(f'Mismatch in {path}')
        print(name, len(items))


def tables(data, fork, fields, clean):
    yield 'distances', header(), comparisons(data, fork)
    yield 'sensitivity', 'target pool model radius_mm trials inscription animal both', sensitivity(data)
    yield 'restoration', 'quality sample line keys alternatives result seal_keys', (
        row for q, z in [(False, False), (True, False), (False, True)]
        for row in recover(clean, q, z))
    yield 'diamond', 'key cisi site grade animal width line', pots(fields, clean)
    yield 'tags', 'site sample fields keys designs with003 fields003 keys003', traces(clean)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    main(args.folder, args.write)
