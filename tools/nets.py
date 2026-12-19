"""Study 134. Test written associations separately from the images on objects."""
import argparse
import csv
import io
import math
import re
from collections import defaultdict
from pathlib import Path

from boundaries import GOOD, STUDIES, read
from seal_styles import CARRY, STROKES

OUT = STUDIES / '134-nets'
FISH = {'220'}
# Alternate brackets are deliberately wider than the plain-fish test.
CORE = {str(n) for n in range(220, 238)}
OPEN = CORE | {'240', '241', '242'}
BROAD = OPEN | {'243', '244', '255', '256', '257'}
SIMPLE = {'151'}
TWO = CARRY | SIMPLE


def pmf(n, positive, draws):
    """Number of positive slots chosen in a uniform subset of draws from n."""
    assert 0 <= positive <= n and 0 <= draws <= n
    total = math.comb(n, draws)
    return {i: math.comb(positive, i) * math.comb(n-positive, draws-i) / total
            for i in range(max(0, draws+positive-n), min(positive, draws)+1)}


def convolution(first, second):
    result = defaultdict(float)
    for i, a in first.items():
        for j, b in second.items():
            result[i+j] += a*b
    return result


def lines(clean, fair=False, media=None):
    groups = defaultdict(set)
    for seq, k, site, medium, grade in clean:
        if (not fair or grade in GOOD) and (not media or medium == media):
            groups[site, medium, seq].add(k)
    return groups


def blocks(groups, carriers, fish, contact=False):
    """Each non-fish slot is eligible to receive one carrier indicator."""
    assert not carriers & fish
    stats = defaultdict(lambda: [0, 0, 0, 0])
    for site, medium, q in groups:
        for i, sign in enumerate(q):
            if sign in fish:
                continue
            pos = bool(fish.intersection(q[max(0, i-1):i+2] if contact else q))
            seen = sign in carriers
            row = stats[site, medium, len(q), i+1]
            row[0] += 1
            row[1] += pos
            row[2] += seen
            row[3] += seen and pos
    for group, row in sorted(stats.items()):
        if row[2]:
            yield (*group, *row)


def test(rows):
    dist = {0: 1.0}
    events = obs = variable = 0
    for *_, n, yes, draws, hits in rows:
        cond = pmf(n, yes, draws)
        if len(cond) > 1:
            variable += draws
        events += draws
        obs += hits
        dist = convolution(dist, cond)
    assert obs in dist and abs(sum(dist.values())-1) < 1e-9
    exp = sum(x*p for x, p in dist.items())
    lo = sum(p for x, p in dist.items() if x <= obs)
    hi = sum(p for x, p in dist.items() if x >= obs)
    return events, variable, obs, round(exp, 4), round(lo, 7), round(hi, 7)


def scores(clean):
    for fair in (False, True):
        for m in (None, 'SEAL', 'TAB'):
            group = lines(clean, fair, m)
            for name, who in [('154-156', CARRY), ('151', SIMPLE), ('combined', TWO)]:
                for label, fish in [('plain', FISH), ('core', CORE), ('open', OPEN), ('broad', BROAD)]:
                    for contact in (False, True):
                        stats = blocks(group, who, fish, contact)
                        yield ('fair' if fair else 'all', m or 'all', name, label,
                               'touch' if contact else 'field', len(group), *test(stats))


def detailed(groups):
    for contact in (False, True):
        for row in blocks(groups, CARRY, FISH, contact):
            yield ('touch' if contact else 'field', *row)


def items(values):
    return ' '.join(map(str, sorted(values)))


def register(fields, groups):
    for (s, m, q), keys in sorted(groups.items()):
        for i, a in enumerate(q):
            if a not in TWO:
                continue
            names = ' '.join(fields[k][0]['cisi'] for k in sorted(keys))
            adjacent = q[max(0, i-1):i] + q[i+1:i+2]
            yield (s, m, ' '.join(q), i+1, a, items(STROKES.intersection(adjacent)),
                   items(BROAD.intersection(q)), items(BROAD.intersection(adjacent)),
                   items(keys), names)


def motif(v):
    if v['symbol'] == 'Fish':
        return 'fish'
    if v['shape'] == 'fish':
        return 'fish_shape'
    return ''


def pictures(fields):
    for k, rr in sorted(fields.items()):
        first = rr[0]
        raw = ' | '.join(r['text'] for r in rr)
        figures = TWO.intersection(re.findall(r'\d{3}', raw))
        if motif(first) or (figures and first['type'].startswith('TAB')):
            yield (k, first['cisi'], first['site'], first['type'], first['condition'],
                   first['shape'], first['symbol'], motif(first), items(figures), raw)


def audit(fields, cat, clean):
    for q, k, s, m, g in clean:
        if not (set(q) & {'229', '230', '240'}):
            continue
        row = fields[k][0]
        meta = cat.get(k, {})
        yield (k, row['cisi'], s, m, g, row['excavation-idno'], meta.get('m77id', ''),
               ' '.join(q), items(TWO.intersection(q)))


def terminals(clean):
    for fair in (False, True):
        group = lines(clean, fair)
        for label, forms in [('229', {'229'}), ('230', {'230'}), ('240', {'240'}),
                             ('229+240', {'229', '240'})]:
            for pool, data in [('all', group), ('tablet', [r for r in group if r[1] == 'TAB'])]:
                qlist = [q for _, _, q in data if forms.intersection(q)]
                yield ('fair' if fair else 'all', pool, label, len(qlist),
                       sum(bool(TWO.intersection(q)) for q in qlist),
                       sum(any(a in TWO and b in forms for a, b in zip(q, q[1:])) for q in qlist))


def collapsed(q):
    return tuple('carrier' if x in CARRY else 'fish' if x in OPEN else
                 'stroke' if x in STROKES else x for x in q)


def compare(rows, fish, mode):
    by = defaultdict(lambda: [0, 0, 0, 0])
    seen = set()
    for s, m, q in rows:
        if mode == 'omit806' and '806' in q:
            continue
        if mode == 'reduced':
            template = s, m, collapsed(q)
            if template in seen:
                continue
            seen.add(template)
        for i, x in enumerate(q):
            if x in fish or (mode in ('figures', 'reduced') and x not in TWO):
                continue
            if mode == 'without_stroke' and STROKES.intersection(q[max(0, i-1):i]+q[i+1:i+2]):
                continue
            tags = tuple(j for j, y in enumerate(q) if y in STROKES) if mode == 'fix_strokes' else ()
            pos, target = bool(fish.intersection(q)), x in CARRY
            r = by[s, m, len(q), i+1, tags]
            r[0] += 1
            r[1] += pos
            r[2] += target
            r[3] += pos and target
    return [(*k, *v) for k, v in sorted(by.items()) if v[2]]


def controls(clean):
    for fair in (False, True):
        group = lines(clean, fair)
        for mode in ('figures', 'fix_strokes', 'without_stroke', 'omit806', 'reduced'):
            for fish, name in ((FISH, 'plain'), (CORE, 'core'), (OPEN, 'open'), (BROAD, 'broad')):
                if mode == 'reduced' and fish != OPEN:
                    continue
                yield ('fair' if fair else 'all', mode, name, *test(compare(group, fish, mode)))


def exclusions(clean):
    groups = {
        'Mound_AB': {240, 303, 1491},
        '229': {1788, 1828, 1829},
        'Mound_E_set': {506, 508, 509, 784},
    }
    groups['all_three'] = set.union(*groups.values())
    for fair in (False, True):
        for name, omit in groups.items():
            group = lines([row for row in clean if row[1] not in omit], fair)
            yield ('fair' if fair else 'all', name, items(omit), *test(compare(group, OPEN, 'figures')))


def matches(clean):
    for fair in (False, True):
        for site, medium, n, i, _, total, positive, assigned, hits in compare(lines(clean, fair), OPEN, 'figures'):
            if assigned < total and 0 < positive < total:
                yield ('fair' if fair else 'all', site, medium, n, i, total-assigned,
                       positive-hits, assigned, hits)


def squares(fields, cat, clean):
    retained = {(k, q) for q, k, s, m, g in clean}
    for k, rr in sorted(fields.items()):
        r = rr[0]
        if r['site'] != 'Harappa':
            continue
        q28 = bool(re.search(r'\bQ\s*28\b', r['room-grid']))
        for v in rr:
            q = tuple(re.findall(r'\d{3}', v['text']))
            if q28 or (r['type'].startswith('SEAL:') and TWO.intersection(q)):
                yield (k, r['cisi'], r['type'], r['condition'], r['excavation-idno'],
                       cat.get(k, {}).get('area', ''), r['room-grid'], r['depth'], r['phase'],
                       v['text'], int((k, q) in retained), items(TWO.intersection(q)),
                       items(OPEN.intersection(q)))


def gaps(fields, clean):
    """Pool sites and media, requiring the outer pair to occur as a whole line."""
    for fair in (False, True):
        index = defaultdict(set)
        for q, k, _, _, grade in clean:
            if len(q) in (2, 3) and (not fair or grade in GOOD):
                index[q].add(k)
        for q, keys in sorted(index.items()):
            if len(q) == 3:
                pair = q[0], q[2]
                matches = index.get(pair, set())
                yield ('fair' if fair else 'all', ' '.join(q), items(keys), q[1],
                       int(q[2] in OPEN), ' '.join(pair), items(matches),
                       ' '.join(fields[k][0]['cisi'] for k in sorted(matches)))


def concordance(fields, cat):
    """Link the three rows on pp. 253–254 by object and by publication ID."""
    for k, name, entry, page, reading in [
            (2831, 'M-313', '2637', 253, '151 231'),
            (240, 'H-73', '4617', 253, '151 231'),
            (2733, 'M-209', '2375', 254, '151 740 231')]:
        r = fields[k][0]
        assert cat[k]['m77id'] == entry and r['cisi'] == name
        assert cat[k]['cisi'].strip().strip('<>') == name
        assert len(fields[k]) == 1 and cat[k]['text_code'] == r['text']
        yield (k, name, entry, page, cat[k]['excavation'], r['condition'],
               r['complete'], r['text'], reading)


def opposite(fields, clean):
    pairs = defaultdict(list)
    tall = {'031', '032', '033', '034', '035'}
    for q, k, site, _, _ in clean:
        r = fields[k][0]
        if site == 'Harappa' and r['type'] == 'TAB:B' and len(fields[k]) == 2:
            pairs[k].append(q)

    def count(q):
        if len(q) == 2 and '700' in q:
            return next(iter(tall.intersection(q)), None)

    for k, seq in sorted(pairs.items()):
        if len(seq) != 2 or sum(bool(count(q)) for q in seq) != 1:
            continue
        side, reverse = sorted(seq, key=lambda q: bool(count(q)))
        r = fields[k][0]
        yield (k, r['cisi'], r['condition'], r['shape'], ' '.join(side),
               ' '.join(reverse), count(reverse), int(side[-1] in OPEN),
               int(side[:2] == ('151', '740')), int('740' in side))


def tables(fields, cat, clean):
    group = lines(clean)
    yield 'tests', 'quality medium figures fish scope lines slots variable observed expected p_le p_ge', scores(clean)
    yield 'blocks', 'scope site medium length position eligible positive assigned hits', detailed(group)
    yield 'figures', 'site medium line position sign adjacent_strokes fish adjacent_fish keys cisi', register(fields, group)
    yield 'pictures', 'key cisi site type grade shape symbol picture signs raw_fields', pictures(fields)
    yield 'prefix', 'key cisi site grade type raw_fields', (
        (k, rr[0]['cisi'], rr[0]['site'], rr[0]['condition'], rr[0]['type'],
         ' | '.join(r['text'] for r in rr)) for k, rr in sorted(fields.items())
        if any('151-740' in r['text'] or '151-231' in r['text'] for r in rr))
    yield 'variants', 'key cisi site medium grade excavation m77 line figures', audit(fields, cat, clean)
    yield 'controls', 'quality mode fish slots variable observed expected p_le p_ge', controls(clean)
    yield 'exclude', 'quality omitted keys slots variable observed expected p_le p_ge', exclusions(clean)
    yield 'contrast', 'quality site medium length position n151 fish151 n154_156 fish154_156', matches(clean)
    yield 'squares', 'key cisi type grade excavation area grid depth phase field included carrier fish', squares(fields, cat, clean)
    yield 'opposite', 'key cisi grade shape line other count last_fish opening has740', opposite(fields, clean)
    yield 'readings', 'key cisi m77 page excavation grade complete digital proposed_equivalent', concordance(fields, cat)
    yield 'gap', 'quality line keys middle last_fish pair pair_keys pair_cisi', gaps(fields, clean)
    yield 'grouping', 'quality medium set lines with_figure after_figure', terminals(clean)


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
