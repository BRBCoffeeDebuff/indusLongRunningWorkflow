"""Study 114. Metal implements, repeated lines and the paired wheels."""
import argparse
import csv
import io
import re
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path
from statistics import mean, median

from boundaries import GOOD, read
from recount import STUDIES, contains

ROOT = STUDIES / '114-metal'
LINE = tuple('821 001 480 850 595 391'.split())
PAIR = ('740', '821')
VARIANTS = [tuple(x.split()) for x in ('821', '820', '002 820', '820 002', '001 820', '820 001')]
METALS = 'Cu Sn Sb As Pb Fe Ni'.split()


def manual(name):
    with (ROOT / (name + '.csv')).open(encoding='utf8') as stream:
        return list(csv.DictReader(stream))


def runs(rows):
    return [tuple(p.split('-')) for r in rows for p in re.findall(r'\d{3}(?:-\d{3})*', r['text'])]


def has(lines, target):
    return any(contains(q, target) for q in lines)


def overlap(q):
    return max((n for n in range(1, len(LINE)+1) for j in range(len(LINE)-n+1)
                if contains(q, LINE[j:j+n])), default=0)


def ledger(fields, cat):
    for k, rows in fields.items():
        for r in rows:
            for q in runs([r]):
                a, b = overlap(q), overlap(q[::-1])
                if max(a, b) < 2 and '821' not in q and not contains(q, ('740','002','820')):
                    continue
                yield [k, r['id'], r['cisi'], cat.get(k, {}).get('excavation', ''), r['site'],
                       r['type'], r['condition'], r['text'], '-'.join(q), a, b, int(contains(q, PAIR))]


def frames(fields, clean):
    full = {q for q, *_ in clean}
    raw = {q for rows in fields.values() for q in runs(rows)}
    intact = {q for q, _, _, _, grade in clean if grade in GOOD}
    for name, pool in [('clean', full), ('fair_plus', intact), ('runs', raw)]:
        for replacement in VARIANTS:
            alt = ('740',) + replacement
            hits = {q for q in pool if contains(q, replacement)}
            support = {q for q in hits if contains(q, alt)}
            matches = {q for q in pool if '821' in q and q != ('821',)
                       and tuple(x for s in q for x in (replacement if s == '821' else (s,))) in pool}
            yield [name, '-'.join(replacement), len(hits), len(support), int(alt in pool),
                   len(matches), ' '.join('-'.join(q) for q in sorted(matches))]


def distribution(clean):
    """Count complete designs once. The right edge is in export order."""
    for name, pool in [
            ('clean', {q for q, *_ in clean}),
            ('fair_plus', {q for q, *_, g in clean if g in GOOD}),
            ('length_3_7', {q for q, *_ in clean if 3<=len(q)<=7}),
            ('no_tools_or_tag', {q for q, _, _, kind, _ in clean if kind not in {'IMPL','TAG'}}),
            ('seals', {q for q, _, _, kind, _ in clean if kind == 'SEAL'}),
            ('local_seals', {q for q, _, place, kind, _ in clean
                             if kind == 'SEAL' and place == 'Mohenjo-daro'}),
            ('tablets', {q for q, _, _, kind, _ in clean if kind == 'TAB'})]:
        for x in VARIANTS[:3] + [VARIANTS[4]]:
            selected = [q for q in pool if contains(q, x)]
            ends = sum(q[-len(x):]==x for q in selected)
            yield [name, '-'.join(x), len(selected), ends, len(selected)-ends,
                   round(100*ends/len(selected),2) if selected else '']


def baseline(clean):
    pool = {q for q, *_ in clean}
    freq = Counter(s for q in pool for s in set(q))
    for code in sorted(freq):
        if freq[code] != freq['821']:
            continue
        for alt in VARIANTS[1:3]:
            hit = [q for q in pool if code in q and len(q)>1
                   and tuple(x for s in q for x in (alt if s==code else (s,))) in pool]
            yield [code, '-'.join(alt), freq[code], len(hit),
                   ' '.join('-'.join(q) for q in sorted(hit))]


def seals(fields):
    for k, rows in fields.items():
        r = rows[0]
        if r['type'] != 'SEAL:S':
            continue
        signs = [s for q in runs(rows) for s in q]
        dim = [float(r[d+'(mm)'] or 0) for d in ('horizontal', 'vertical')]
        length = len(signs)
        yield dict(key=k, obj=r['cisi'], site=r['site'], size=max(dim), both=min(dim)>0,
                   quality=r['condition'] in GOOD, whole=r['preservation']=='complete',
                   single='820' in signs, double='821' in signs, codes=length,
                   expanded=length+signs.count('821'))


def sizes(fields):
    records = list(seals(fields))
    for screen, test in [('measured', lambda r: r['size']>0),
                         ('fair_plus', lambda r: r['quality'] and r['both']),
                         ('intact', lambda r: r['quality'] and r['both'] and r['whole'])]:
        cases = [r for r in records if test(r) and r['double'] and r['key'] != 2221]
        controls = [r for r in records if test(r) and not r['double']]
        for r in cases:
            local = [s for s in controls if s['site']==r['site']]
            groups = [('all', controls), ('single', [s for s in controls if s['single']]),
                      ('site', local), ('site_single', [s for s in local if s['single']])]
            for scale in ['codes', 'expanded']:
                for delta in (0, 1):
                    groups.append((scale+'_'+str(delta), [s for s in local if abs(s[scale]-r[scale])<=delta]))
            for g, pool in groups:
                x = [s['size'] for s in pool]
                lt, eq = sum(a < r['size'] for a in x), x.count(r['size'])
                yield [screen, r['obj'], r['key'], r['size'], r['codes'], g, len(x),
                       round(median(x), 3) if x else '', lt, eq,
                       round(100*(lt+.5*eq)/len(x), 2) if x else '']


def metrics(sample, a):
    def span(values):
        v = list(values)
        return max(v) - min(v)

    def difference(norm):
        rows = [[a[k][m] for m in METALS] for k in sample]
        if norm:
            rows = [[x*100/sum(row) for x in row] for row in rows]
        return mean(sum(abs(x-y) for x, y in zip(u,v)) for u, v in combinations(rows, 2))

    return [round(t, 6) for t in (span(a[k]['Sn'] for k in sample),
            span(100*a[k]['Sn']/(a[k]['Sn']+a[k]['Cu']) for k in sample),
            difference(False), difference(True))]


def chemical(room, a, hits, traces):
    pools = {'room':{r['dk'] for r in room} & a.keys(),
             'tools':{r['dk'] for r in room if r['tool']=='1'} & a.keys(),
             'table':set(a), 'table_no_trace':set(a)-traces}
    for label, target in [('catalogue', hits), ('omit_7854', hits-{'7854'}),
                          ('omit_tang', hits-{'7856'})]:
        observed = metrics(sorted(target), a)
        for pool, candidates in pools.items():
            subsets = [metrics(g,a) for g in combinations(sorted(candidates),len(target))]
            for i, metric in enumerate(['tin_span','tin_adjusted_span','metal_L1','metal_L1_normalized']):
                vals = [x[i] for x in subsets]
                yield [label, pool, len(candidates), len(target), metric, observed[i],
                       sum(x<=observed[i] for x in vals), len(vals), round(median(vals),6)]


def compare(room, a, hits):
    tools = {r['dk'] for r in room if r['tool']=='1'}
    bronze = {r['dk'] for r in room if r['tool']=='1' and r['register']=='bronze'}
    for label, drop, neg in [('catalogue',set(),set()), ('omit_7854',{'7854'},set()),
                             ('omit_both',{'7854','7856'},set()), ('tang_uncertain',set(),{'7856'}),
                             ('keep_only_7535',set(),{'7854','7856'})]:
        active = hits-drop-neg
        for desc, pool, positive in [('register', tools, bronze),
                                     ('room_list', tools, bronze-{'7856'})] + [
                (str(n)+'pct_'+g, pool, {k for k in pool if a[k]['Sn']>=n})
                for n in [1,2,5,7,8] for g, pool in [('tools',tools & a.keys()),
                                            ('room',{r['dk'] for r in room} & a.keys())]]:
            pool = pool-drop
            positive = (positive & pool)
            count = len(active & positive)
            draws = len(pool & active)
            at_least = sum(comb(len(positive),i)*comb(len(pool-positive),draws-i)
                           for i in range(count, draws+1))
            yield [label, desc, len(positive), count, len(pool-positive), draws-count, at_least,
                   comb(len(pool),draws)]


def masses(room, a):
    items = {r['dk']:(float(r['grams']), int(r['units'])) for r in room if r['grams']}
    ref, units = items['7535']
    axes = [items[k] for k in ('7535','7855') if k in items]
    pooled = sum(m for m, _ in axes)/sum(n for _, n in axes)
    for k, (mass, count) in items.items():
        expected = ref * count / units
        yield [k, mass, count, round(mass/count,4), round(expected,4), round(mass/expected,4),
               *[round(expected*a['7535'][s]/mass,4) for s in ('Cu','Sn')],
               *[round(expected*a['7535'][s]/a[k][s],4) if k in a else '' for s in ('Cu','Sn')],
               round(pooled * count, 4) if k in ('7535','7855') else '']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    fields, cat, clean = read(args.folder)
    def table(name, header, rows):
        stream = io.StringIO()
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)
        dest = ROOT / (name + ".csv")
        if args.write:
            dest.write_text(stream.getvalue(), encoding="utf8")
        elif dest.read_text(encoding="utf8") != stream.getvalue():
            raise ValueError("Mismatch in " + name)

    room, assays = manual('room'), manual('assays')
    a = {r['dk']:{m:float(r[m]) if r[m]!='tr' else 0 for m in METALS} for r in assays}
    traces = {r['dk'] for r in assays if 'tr' in r.values()}
    for r in room:
        if r['key']:
            assert cat[int(r['key'])]['excavation'] == 'DK'+r['dk']
    hits = {r['dk'] for r in room if r['key'] and has(runs(fields[int(r['key'])]),LINE)}
    assert hits == {'7535','7854','7856'}
    assert not any(has(runs(rows), ('820','820')) for rows in fields.values())
    table('witnesses', 'key id object excavation site type grade raw segment longest_forward longest_reverse pair',
          ledger(fields, cat))
    table('frames', 'screen replacement designs after_740 whole_740 matched frames_from_821', frames(fields, clean))
    table('edges', 'screen pattern designs at_end other percent_at_end', distribution(clean))
    table('baseline', 'code replacement designs matches witnesses', baseline(clean))
    table('size', 'screen object key mm codes controls n median smaller equal percentile', sizes(fields))
    table('chemistry', 'which pool n selected metric value at_least_as_close draws median', chemical(room,a,hits,traces))
    table('association', 'which group positives hits_positive negatives hits_negative at_least draws',
          compare(room,a,hits))
    table('mass', 'dk grams proposed grams_per_unit expected_g ratio implied_Cu_pct implied_Sn_pct '
          'mass_from_Cu_g mass_from_Sn_g pooled_axes_in_sample_g', masses(room,a))
    print('Study 114 checked eight tables.')


if __name__ == '__main__':
    main()
