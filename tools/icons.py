"""Study 129. Separate pictures, tablet shapes and signs. Compare both edges of J250."""
import argparse
import csv
import io
from collections import defaultdict
from itertools import combinations
from pathlib import Path

from boundaries import GOOD, STUDIES, read
from fish import clean, contrasts, runs, words

OUT = STUDIES / '129-icons'
SINGLE = '+220+'
ARROW = '+520-220-415+'
FORK = '+400-740-760-'
A, B = ('368', '817'), ('776', '495')


def harappa(fields):
    return {k: rr for k, rr in fields.items()
            if rr[0]['site'] == 'Harappa' and rr[0]['type'].startswith('TAB')}


def crosswalk(fields, cat):
    """Link by Mahadevan and check both names and find number against the long file."""
    with (OUT / 'single.csv').open() as src:
        for item in csv.DictReader(src):
            m, name = item['m77'], item['cisi']
            k, = [k for k, a in cat.items() if a['site'] == 'Harappa' and a['m77id'] == m]
            a, b = fields[k][0], cat[k]
            if (a['cisi'] != name or b['cisi'].strip(' <>') != name or
                    not b['excavation'] or not a['excavation-idno'].startswith(b['excavation'])):
                raise ValueError(f'Check link for {m}')
            yield int(m), k, name, b['excavation'], b['id_no'], a['condition'], a['symbol'], (
                sum(r['text'] == SINGLE for r in fields[k])), display(fields[k])


def display(rows):
    return ' | '.join(r['text'] for r in rows)


def scenarios(fields, linked):
    """Two deliberate extremes for isolated 220. Do not alter inline signs or source data."""
    yield 'as_coded', fields
    yield 'omit_single', {k: kept for k, rr in fields.items()
                          if (kept := [r for r in rr if r['text'] != SINGLE])}
    augmented = fields.copy()
    for k in linked:
        rr = fields[k]
        if all(r['text'] != SINGLE for r in rr):
            augmented[k] = rr + [dict(rr[0], text=SINGLE, complete='Y')]
    yield 'add_sample', augmented


def sensitivity(fields, linked):
    for mode, ff in scenarios(fields, linked):
        total = sum(any('220' in r['text'] for r in rr) for rr in harappa(ff).values())
        rows = [r for r in contrasts(ff) if r[4] == '220']
        for after in (True, False):
            sub = [r for r in rows if bool(r[7]) == after]
            three = [r for r in sub if r[10] == '3']
            yield (mode, total, int(after), len({r[0] for r in sub}), len({r[0] for r in three}),
                   len({r[5:7] for r in sub}), len({r[5:7] for r in three}),
                   words(sorted({r[0] for r in sub})))


def identified(rr):
    """Return one unordered pair only if both fields satisfy the Study 128 clean rule."""
    if len(rr) == 2 and all(clean(r) for r in rr):
        return tuple(sorted(tuple(next(runs(r['text']))) for r in rr))


def suffixes(pair):
    return tuple(sorted(line[-2:] for line in pair))


def matches(pair):
    return tuple(int(s in suffixes(pair)) for s in (A, B))


def mask(designs):
    """Drop one full pair at a time, keeping at least one hidden sign per side."""
    counts = defaultdict(set)
    for d in designs:
        counts[suffixes(d)].add(d)
    for d in designs:
        alt = counts[suffixes(d)] - {d}
        yield (*map(words, d), *map(words, suffixes(d)), len(alt),
               ' | '.join(' / '.join(map(words, p)) for p in sorted(alt)))


def tails(ff):
    for k, rr in ff.items():
        d = identified(rr)
        if d and any(matches(d)):
            yield (k, rr[0]['cisi'], rr[0]['condition'], rr[0]['type'], rr[0]['shape'],
                   *map(words, d), *matches(d), int(min(map(len, d)) >= 3))


def room_pairs(ff):
    """Pairs of incised steatite tablets sharing a legible ending, same group counted once."""
    objects = {}
    for k, rr in ff.items():
        a = rr[0]
        if a['type'] != 'TAB:I' or a['material'] != 'Steatite':
            continue
        ends = set()
        for r in rr:
            last = list(runs(r['text']))[-1]
            if r['text'].endswith('+') and len(last) >= 2 and not {'000','999'}.intersection(last[-2:]):
                ends.add(tuple(last[-2:]))
        if ends:
            objects[k] = ends
    pairs = list(combinations(sorted(objects), 2))
    for group, sub in [('all', pairs), ('one_and_two', [(k, j) for k, j in pairs
                         if {len(objects[k]), len(objects[j])} == {1, 2}]),
                       ('J250_J329', [(1784, 1054)])]:
        yield (group, len(sub), sum(bool(objects[k] & objects[j]) for k, j in sub),
               sum(A in objects[k] & objects[j] for k, j in sub))


def shape_test(ff):
    for quality in ('all', 'complete', 'fair_plus'):
        for group in ('fish_shape', 'other_shape'):
            pairs = defaultdict(set)
            for k, rr in ff.items():
                if (rr[0]['shape'] == 'fish') != (group == 'fish_shape'):
                    continue
                if quality != 'all' and not identified(rr):
                    continue
                if quality == 'fair_plus' and rr[0]['condition'] not in GOOD:
                    continue
                pairs[tuple(sorted(r['text'] for r in rr))].add(k)
            for tag, keep in [('line_220', lambda t: t != SINGLE and '220' in t),
                              ('trio', lambda t: t == '+690-368-817+'),
                              ('tail', lambda t: t.endswith('368-817+'))]:
                hits = [p for p in pairs if any(map(keep, p))]
                yield (quality, group, tag, sum(map(len, pairs.values())), sum(len(pairs[p]) for p in hits),
                       len(pairs), len(hits), words(sorted(k for p in hits for k in pairs[p])))


def rare_lines(groups, lengths):
    """Exact chance of a shared whole field as rare as the observed one, across media.

    Enumerate incised assignments. Count avoiding relief assignments by stratum.
    Each unique two-field design participates in at most one medium.
    """
    from collections import Counter
    from itertools import product
    from math import comb, prod

    strata = defaultdict(list)
    observed = defaultdict(set)
    counts = Counter()
    for d, labels in groups.items():
        if len(labels) != 1:
            continue
        medium, fish = next(iter(labels))
        strata[medium, tuple(sorted(map(len, d))) if lengths else ()].append((d, fish))
        counts.update(set(d))
        if fish:
            observed[medium].update(d)
    shared = observed['TAB:I'] & observed['TAB:B']
    threshold = min(counts[line] for line in shared)
    rare = {q for q in counts if counts[q] <= threshold}
    incised, relief = [], []
    for (medium, _), designs in strata.items():
        need = sum(fish for d, fish in designs)
        if not need:
            continue
        options = [rare.intersection(d) for d, fish in designs]
        if medium == 'TAB:I':
            incised.append(combinations(options, need))
        elif medium == 'TAB:B':
            relief.append((options, need))
        else:
            raise ValueError(medium)
    total = prod(comb(len(opts), n) for opts, n in relief)
    ways = hits = 0
    for blocks in product(*incised):
        lines = {q for block in blocks for variant in block for q in variant}
        miss = prod(comb(sum(x.isdisjoint(lines) for x in opts), n) for opts, n in relief)
        ways += total
        hits += total - miss
    return threshold, ' | '.join(map(words, sorted(shared))), hits, ways


def scan(ff):
    for quality in ('all_complete', 'fair_plus'):
        designs = defaultdict(set)
        for rr in ff.values():
            if quality == 'fair_plus' and rr[0]['condition'] not in GOOD:
                continue
            if (d := identified(rr)):
                designs[d].add((rr[0]['type'], rr[0]['shape'] == 'fish'))
        for lengths in (False, True):
            yield (quality, int(lengths), sum(len(x) == 1 for x in designs.values()),
                   *rare_lines(designs, lengths))


def inventory(fields):
    for k, rr in fields.items():
        a = rr[0]
        tags = []
        if any(r['text'] == SINGLE for r in rr):
            tags.append('single')
        if a['site'] == 'Harappa' and a['type'].startswith('TAB'):
            if a['symbol'] == 'Fish' or a['shape'] == 'fish':
                tags.append('picture_or_shape')
            if any(r['text'] == ARROW for r in rr):
                tags.append('arrow')
            if any(r['text'].startswith(FORK) for r in rr):
                tags.append('fork')
            if any(r['text'].endswith(('368-817+', '776-495+')) for r in rr):
                tags.append('tail')
            if k in {1350, 250}:
                tags.append('review')
        if tags:
            yield (k, a['cisi'], words(tags), a['excavation-idno'], a['type'], a['material'],
                   a['shape'], a['symbol'], a['condition'], a['preservation'], display(rr))


def tables(fields, cat, _):
    ff = harappa(fields)
    ids = list(crosswalk(ff, cat))
    yield 'links', 'm77 key cisi find plate grade motif standalone fields', ids
    yield 'inventory', 'key cisi tags raw_id type material shape motif grade preservation fields', inventory(fields)
    yield 'coding', 'mode harappa_with_220 following keys three_keys pairs three_pairs ids', sensitivity(
        fields, [r[1] for r in ids])
    yield 'matches', 'key cisi grade type shape field1 field2 tail368 tail776 both_extend', tails(ff)
    designs = {d for rr in ff.values() if (d := identified(rr)) and min(map(len, d)) >= 3}
    yield 'mask', 'field1 field2 end1 end2 alternatives other_pairs', mask(designs)
    yield 'overlap', 'sample pairs any_shared shared368', room_pairs(ff)
    yield 'scan', 'sample length_matched designs max_frequency shared hits allocations', scan(ff)
    yield 'shapes', 'grade group test keys hits designs hit_designs hit_keys', shape_test(ff)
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
