"""Study 135. Try to predict an unseen tablet's other field from related lines."""
import argparse
import csv
import io
from collections import Counter, defaultdict
from pathlib import Path

from boundaries import GOOD, STUDIES, read
from layers import index
from panels import bars

OUT = STUDIES / '135-reverse'
OPENING = ('151', '740')
ROOM = {506, 508, 509}
ORDER = ('end', 'start', 'middle')
BOTH = ('relief', 'incised')


def normalize(q, key):
    # Dales & Kenoyer fig. 13.46 i–k. Keep different reverses, if any.
    if key in ROOM:
        assert q in {OPENING + ('221',), OPENING + ('222',)}
        return OPENING + ('222',)
    return q


def paired(records, technique='relief', mode='all'):
    groups = defaultdict(set)
    for r in records:
        if r['status'] != 'paired' or r['medium'] != technique:
            continue
        if mode == 'fair' and r['grade'] not in GOOD:
            continue
        k = r['key']
        q = normalize(tuple(r['companion'].split()), k)
        if mode == 'outside' and q[:2] == OPENING:
            continue
        groups[q, r['strokes']].add(k)
    return groups


def omit(q, position):
    return {'end': q[:-1], 'start': q[1:], 'middle': q[:1]+q[2:]}[position]


def mode_of(counts):
    freq = Counter(counts)
    top = max(freq.values(), default=0)
    return tuple(sorted(k for k, n in freq.items() if n == top))


def show(seq):
    return ' '.join(map(str, sorted(seq)))


def classify(counts, truth):
    return 'none' if not counts else 'tie' if len(counts) > 1 else (
        'full' if counts == truth else 'partial' if counts[0] in truth else 'wrong')


def holdout(groups, n, position):
    """Withhold the full set of outcomes of each companion, including its copies."""
    labels = defaultdict(set)
    peers = defaultdict(list)
    for q, y in groups:
        if len(q) == n:
            labels[q].add(y)
    for q in sorted(labels):
        peers[omit(q, position)].append(q)
    for q, outcomes in sorted(labels.items()):
        frame = omit(q, position)
        other = [v for v in peers[frame] if v != q]
        values = tuple(sorted({y for v in other for y in labels[v]}))
        base = mode_of(y for v in labels if v != q for y in labels[v])
        true = tuple(sorted(outcomes))
        ids = show(k for y in true for k in groups[q, y])
        refs = show(k for v in other for y in labels[v] for k in groups[v, y])
        yield dict(line=' '.join(q), keys=ids, truth=show(true), pairs=len(true),
                   known=' '.join(frame), witnesses=len(other), witness_keys=refs,
                   votes=show(values), baseline=show(base), result=classify(values, true),
                   control=classify(base, true))


def report(rows, minimum):
    use = [r for r in rows if r['witnesses'] >= minimum]
    calls = [r for r in use if r['result'] != 'tie']
    def hits(key):
        return sum(r[key] in ('full', 'partial') for r in calls)
    def complete(key):
        return sum(r[key] == 'full' for r in calls)
    return (len(rows), len(use), len(calls), len({r['known'] for r in calls}),
            sum(r['pairs'] for r in calls), hits('result'), hits('control'),
            complete('result'), complete('control'), sum(r['control'] == 'tie' for r in calls))


def runs(records):
    for technique in BOTH:
        for mode in ('all', 'fair', 'outside'):
            groups = paired(records, technique, mode)
            for n in sorted({len(q) for q, _ in groups if len(q) >= 3}):
                for position in (ORDER if n == 3 else ('end',)):
                    yield (technique, mode, n, position), list(holdout(groups, n, position))


def trials(fields, cat, clean, medium='TAB:B', n=3, fair=False):
    """Each legible n-sign line is a possible question. Is its partner a tally?"""
    by_key = defaultdict(list)
    for q, k, site, _, grade in clean:
        if site == 'Harappa' and fields[k][0]['type'] == medium and (not fair or grade in GOOD):
            by_key[k].append(q)
    for k, lines in sorted(by_key.items()):
        if len(fields[k]) != 2 or len(lines) != 2 or 'reconstru' in cat.get(k, {}).get('notes', '').lower():
            continue
        for i, q in enumerate(lines):
            if len(q) == n:
                line = normalize(q, k)
                yield k, line, lines[1-i]


def simple(q, broad=False):
    if broad and len(q) == 2 and '700' in q:
        short = q[1 - q.index('700')]
        if short in {'001', '002', '003', '004', '005'}:
            return int(short)
    return bars(q) or 0


def presence(fields, sample, broad=False, position='end'):
    """Remove every key carrying the test line before examining any other lines."""
    grouped = defaultdict(set)
    for k, line, rev in sample:
        grouped[line, bool(simple(rev, broad))].add(k)
    for (line, truth), keys in sorted(grouped.items()):
        omit_keys = {j for j, q, _ in sample if line == q}
        frame = omit(line, position)
        pool = [(q, v) for (q, v), ks in grouped.items() if ks - omit_keys and omit(q, position) == frame]
        bits = {v for q, v in pool}
        guess = 'none' if not bits else 'mixed' if len(bits) > 1 else ('yes' if True in bits else 'no')
        others = {' '.join(rev) for j, q, rev in sample if j in keys and q == line}
        yield dict(line=' '.join(line), keys=show(keys),
                   objects=' '.join(fields[k][0]['cisi'] for k in sorted(keys)),
                   other=' | '.join(sorted(others)), actual='yes' if truth else 'no',
                   known=' '.join(frame), witnesses=len({q for q, v in pool}), call=guess,
                   simple_rule='no' if '700' in line else 'yes')


def family_runs(fields, cat, clean):
    for medium in ('TAB:B', 'TAB:I'):
        for n in (3, 4, 5):
            for fair in (False, True):
                sample = list(trials(fields, cat, clean, medium, n, fair))
                for broad in (False, True):
                    for pos in (ORDER if n == 3 else ('end',)):
                        params = (medium, n, 'fair' if fair else 'all', 'either' if broad else 'tall', pos)
                        yield params, list(presence(fields, sample, broad, pos))


def family_score(rows):
    calls = [r for r in rows if r['call'] in ('yes', 'no')]
    return (len(rows), sum(r['actual'] == 'yes' for r in rows), len(calls),
            len({r['known'] for r in calls}), sum(r['call'] == 'yes' for r in calls),
            sum(r['call'] == r['actual'] for r in calls), sum(r['actual'] == 'yes' for r in calls),
            sum(r['simple_rule'] == r['actual'] for r in calls))


def variants(records):
    choices = [
        ('catalogue', set(), {}), ('two_218', set(), {1249: 2}), ('omit_218', {1249}, {}),
        ('exclude_777', {1668}, {}), ('both_out', {1249, 1668}, {}),
        ('two_without_777', {1668}, {1249: 2}), ('no_trench11', {784}, {}),
        ('omit_818', {1707}, {}), ('no_1996', {r['key'] for r in records if r['field'].startswith('H96-')}, {})]
    for name, skip, change in choices:
        for mode in ('all', 'outside'):
            sample = [dict(r, strokes=change.get(r['key'], r['strokes']))
                      for r in records if r['key'] not in skip]
            rows = list(holdout(paired(sample, 'relief', mode), 3, 'end'))
            yield name, mode, *report(rows, 1)


def inventory(fields, cat):
    for k, rr in sorted(fields.items()):
        raw = ' | '.join(r['text'] for r in rr)
        r, meta = rr[0], cat.get(k, {})
        if any(x in raw for x in ('740-336', '151-740', '151-231')) or (
                r['site'] == 'Harappa' and r['type'] == 'TAB:B' and
                ('740-176' in raw or '390-004' in raw or '740-177' in raw or
                 meta.get('excavation', '').startswith('J') or k == 376)):
            yield (k, r['cisi'], r['site'], r['type'], r['condition'], meta.get('excavation', ''),
                   meta.get('m77id', ''), meta.get('area', ''), meta.get('house', ''), r['depth'],
                   r['color'], r['shape'], r['symbol'], raw, ' | '.join(t['dir.'] for t in rr))


def readings(fields, cat):
    """Only the stroke group is varied. The print reading is a manual observation."""
    for k, name, m77, count in [(1249, 'H-218', '5293', 2), (1707, 'H-818', '4376', 3),
                                (1706, 'H-817', '4369', 2), (1362, 'H-341', '4419', 2),
                                (1774, 'H-892', '4451', 4)]:
        a, b = fields[k]
        m = cat[k]
        assert name == a['cisi'] == m['cisi'].strip().strip('<>') and m77 == m['m77id']
        assert a['excavation-idno'] == m['excavation'] + m['id_no']
        yield (k, name, m['excavation'], m['id_no'], m77, a['text'], b['text'], count)


def tables(fields, cat, clean):
    records = list(index(fields, cat, clean))
    suite = list(runs(records))
    head = 'technique condition length changed'
    cols = 'lines eligible calls frames pairs right base_right full base_full base_ties'
    yield 'comparison', head+' needed '+cols, (
        (*key, need, *report(rows, need)) for key, rows in suite for need in (2, 1))
    yield 'predictions', head+' '+' '.join(suite[0][1][0]), (
        (*key, *r.values()) for key, rows in suite for r in rows)
    yield 'sensitivity', 'edition condition '+cols, variants(records)
    families = list(family_runs(fields, cat, clean))
    meta = 'type length quality definition changed'
    yield 'presence', meta+' '+' '.join(families[0][1][0]), (
        (*params, *row.values()) for params, rows in families for row in rows)
    yield 'format', meta+' pairs yes calls frames predict_yes right always_yes simple_rule', (
        (*params, *family_score(rows)) for params, rows in families)
    yield 'registry', 'key object site type grade field m77 area square depth color shape symbol raw directions', inventory(fields, cat)
    yield 'review', 'key object field number m77 line reverse other_count', readings(fields, cat)
    yield 'designs', 'technique line strokes keys objects', (
        (technique, ' '.join(seq), n, show(keys), ' '.join(fields[k][0]['cisi'] for k in sorted(keys)))
        for technique in BOTH for (seq, n), keys in sorted(paired(records, technique).items()))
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
