"""Study 113. Kalibangan pieces, three-sign fields and the chevron."""
import argparse
import csv
import io
import re
from collections import Counter, defaultdict
from itertools import combinations, permutations
from math import comb
from pathlib import Path
from statistics import median

from boundaries import GOOD, read
from recount import STUDIES, contains

ROOT = STUDIES / '113-pieces'
TRIPLE = ('740', '840', '013')
STROKES = {'001', '031'}
CHEVRON = '480'


def manual(name):
    with (ROOT / (name + '.csv')).open(encoding='utf8') as stream:
        return list(csv.DictReader(stream))


def span(piece, plate, cm, end):
    return cm * (int(piece['right']) - int(piece['left'])) / (int(plate[end]) - int(plate['zero_cm']))


def register(pieces, fields):
    other = {r['reg']: r for r in manual('comparison')}
    second = {(r['figure'], r['number']): r for r in manual('second_views')}
    scales = manual('scales')
    for row in pieces:
        n = int(row['item'])
        plate, = [p for p in scales if int(p['first']) <= n <= int(p['last'])]
        width = span(row, plate, 3, 'three_cm')
        reg = row['reg']
        alt = other.get(reg, {})
        diff = [k for k in ['area', 'level', 'prongs'] if row[k] and alt.get(k) and row[k] != alt[k]]
        rec = fields[int(row['key'])][0] if row['key'] else {}
        if rec:
            assert rec['excavation-idno'].split()[-1] == reg
        v = second.get((alt.get('figure'), alt.get('number')))
        width2 = span(v, v, 4, 'four_cm') if v else None
        yield [n, reg, plate['figure'], row['area'], row['square'], row['level'], row['mark'],
               row['prongs'], row['key'], rec.get('cisi'), rec.get('text'), rec.get('condition'),
               alt.get('figure'), alt.get('number'), alt.get('area'), alt.get('level'), alt.get('prongs'),
               ' '.join(diff), round(width, 2), round(width2, 2) if v else None, row['note']]


def pairs(group):
    return sum(comb(count, 2) for count in Counter(group).values())


def base_tests(pieces, ledger):
    known = [r for r in pieces if r['prongs']]
    codes = {r[0] for r in ledger if r[10] == '+480+'}
    for name, group in [
            ('reported', known),
            ('without_uncertain', [r for r in known if r['item'] not in {'14', '21', '28'}]),
            ('area_1', [r for r in known if r['area'] == '1']),
            ('area_1_late', [r for r in known if r['area'] == '1' and r['level'] == 'late']),
            ('export_chevrons', [r for r in known if r['mark'] != 'chevron' or int(r['item']) in codes])]:
        chevrons = [r['prongs'] for r in group if r['mark'] == 'chevron']
        bases = [r['prongs'] for r in group]
        same_mark = [(a, b) for a, b in combinations(group, 2) if a['mark'] == b['mark']]
        hits = sum(a['prongs'] == b['prongs'] for a, b in same_mark)
        mode = Counter(bases).most_common(1)[0][0]
        observed = pairs(chevrons)
        total = comb(len(group), len(chevrons))
        ge = sum(pairs(sample) >= observed for sample in combinations(bases, len(chevrons)))
        yield [name, len(group), ' '.join(sorted(bases)), mode, len(chevrons), ' '.join(sorted(chevrons)),
               chevrons.count(mode), max(Counter(chevrons).values()), observed, comb(len(chevrons), 2),
               ge, total, hits, len(same_mark), pairs(bases) - hits, comb(len(bases), 2) - len(same_mark)]


def sizes(ledger):
    for source, col in [('chapter_9', 18), ('chapter_21', 19)]:
        for tag, test in [('chevrons', True), ('other', False)]:
            obs = [r for r in ledger if (r[6] == 'chevron') == test and r[col] is not None]
            values = [r[col] for r in obs]
            yield [source, tag, len(obs), min(values), round(median(values), 2), max(values),
                   ' '.join(str(r[0]) for r in obs)]


def site_codes(rows):
    return sorted({r[2] for r in rows if r[2] != 'Unknown'})


def group_table(clean, fields):
    for screen, include in [('all', lambda r: True), ('omit_5495', lambda r: r[1] != 5495),
                            ('fair_plus', lambda r: r[4] in GOOD)]:
        groups = defaultdict(list)
        for r in clean:
            if len(r[0]) == 3 and include(r):
                groups[r[0]].append(r)
        for q, rows in sorted(groups.items(), key=lambda p: (-len(site_codes(p[1])), -len(p[1]), p[0])):
            ks = sorted({r[1] for r in rows})
            media = sorted({r[3] for r in rows})
            sites = site_codes(rows)
            profiles = {tuple(sorted(x['text'] for x in fields[k])) for k in ks}
            yield [screen, ' '.join(q), len(rows), len(ks), len(sites), len(media), len(profiles),
                   ' | '.join(sites), ' '.join(media), ' '.join(map(str, ks)),
                   ' '.join(fields[k][0]['cisi'] for k in ks)]


def witnesses(clean, fields, cat):
    for q, k, s, m, g in clean:
        if not (contains(q, TRIPLE[:2]) or contains(q, TRIPLE[1:])):
            continue
        rec = fields[k][0]
        yield [k, rec['cisi'], s, m, rec['type'], rec['material'], rec['symbol'], g, ' '.join(q),
               int(q == TRIPLE), int(contains(q, TRIPLE)), ' | '.join(r['text'] for r in fields[k]),
               cat.get(k, {}).get('excavation', rec['excavation-idno'])]


def order_tests(clean):
    for query in [TRIPLE[:2], TRIPLE[1:], *permutations(TRIPLE)]:
        for test in ('equal', 'anywhere'):
            hits = [r for r in clean if (r[0] == query if test == 'equal' else contains(r[0], query))]
            yield [' '.join(query), test, len(hits), len({r[0] for r in hits}), len(site_codes(hits)),
                   ' '.join(str(r[1]) for r in hits)]


def preceding(q, code):
    return {a for a, b in zip(q, q[1:]) if b == code and a not in {'000', '999'}}


def rates(designs):
    seen, single = Counter(), Counter()
    for q in set(designs):
        for code in set(q[1:]):
            left = preceding(q, code)
            if left:
                seen[code] += 1
                single[code] += bool(left & STROKES)
    return {code: (single[code], n) for code, n in sorted(seen.items())}


def chevron_tests(clean):
    variants = [('all', clean),
                ('fair_plus', [r for r in clean if r[4] in GOOD]),
                ('without_821_001_480', [r for r in clean if not contains(r[0], ('821', '001', CHEVRON))]),
                ('without_215', [r for r in clean if '215' not in r[0]]),
                ('without_both', [r for r in clean if '215' not in r[0] and
                                  not contains(r[0], ('821', '001', CHEVRON))]),
                ('no_tools_tags_rods', [r for r in clean if r[3] not in {'IMPL', 'TAG', 'ROD'}]),
                ('combine_heights', [(tuple('001' if x == '031' else x for x in r[0]), *r[1:]) for r in clean])]
    variants.extend(('omit_' + s, [r for r in clean if r[2] != s])
                    for s in sorted({r[2] for r in clean if CHEVRON in r[0][1:]}))
    variants.extend((m, [r for r in clean if r[3] == m]) for m in ['SEAL', 'POT', 'TAB'])
    for test, rows in variants:
        stats = rates(q for q, *_ in rows)
        a, b = stats[CHEVRON]
        for sign, (x, n) in sorted(stats.items(), key=lambda p: (-p[1][0] / p[1][1], p[0])):
            if n >= b:
                yield [test, sign, x, n, round(x/n, 5), int(b*x > n*a), int(b*x == n*a)]


def chevrons(fields, cat, clean):
    accepted = {(k, q) for q, k, *_ in clean}
    for k, rows in fields.items():
        for r in rows:
            seq = r['text']
            if CHEVRON not in seq:
                continue
            simple = re.fullmatch(r'\+\d{3}(-\d{3})*\+', seq)
            passed = simple and r['complete'] == 'Y' and (k, tuple(seq[1:-1].split('-'))) in accepted
            # No joining across a slash, damage or an unknown sign.
            left = {m[1] for m in re.finditer(r'(?<!\d)(\d{3})-480(?!\d)', seq)} - {'000', '999'}
            yield ['complete' if passed else 'excluded', k, r['id'], r['cisi'], r['site'],
                   r['type'], r['condition'], seq, ' '.join(sorted(left)),
                   int(bool(left & STROKES)) if left else None, ' | '.join(x['text'] for x in rows),
                   cat.get(k, {}).get('text_code')]



def site_distribution(population, count):
    """Numbers of draws with each set of sites, without replacement within class."""
    dist = Counter({(0, frozenset()): 1})
    for site, n in sorted(Counter(population).items()):
        updated = Counter()
        for (size, sites), ways in dist.items():
            for take in range(min(count - size, n) + 1):
                included = sites | {site} if take else sites
                updated[size + take, included] += ways * comb(n, take)
        dist = updated
    result = {sites: ways for (size, sites), ways in dist.items() if size == count}
    assert sum(result.values()) == comb(len(population), count)
    return result


def coverage(clean):
    for name, allow in [('all', lambda k, g: True), ('omit_5495', lambda k, g: k != 5495),
                        ('fair_plus', lambda k, g: g in GOOD)]:
        pools = defaultdict(dict)
        chosen = {}
        for q, k, site, medium, grade in clean:
            if len(q) == 3 and site != 'Unknown' and allow(k, grade):
                pools[medium][k] = site
                if q == TRIPLE:
                    chosen[k] = (medium, site)
        for keep in (True, False):
            observed = len({s for m, s in chosen.values()})
            need = Counter(m for m, s in chosen.values())
            if not keep:
                assert {s for m, s in chosen.values() if m == 'TAB'} == {'Harappa'}
                need['TAB'] = 1
            counts = Counter({frozenset(): 1})
            for m, n in sorted(need.items()):
                draws = site_distribution(pools[m].values(), n)
                new = Counter()
                for a, x in counts.items():
                    for b, y in draws.items():
                        new[a | b] += x * y
                counts = new
            equal_or_more = sum(w for sites, w in counts.items() if len(sites) >= observed)
            total = sum(counts.values())
            info = ' '.join(f'{m}={n}/{len(pools[m])}' for m, n in sorted(need.items()))
            yield [name, 'keys' if keep else 'one_tablet', info, observed, equal_or_more, total,
                   round(equal_or_more / total, 5)]


def follow_up(fields, clean):
    accepted = {(k, '+' + '-'.join(q) + '+') for q, k, *_ in clean}
    for group in ('complete', 'excluded', 'excluded_without_slashes'):
        pairs_by_design = defaultdict(set)
        for k, rows in fields.items():
            for row in rows:
                text = row['text']
                passing = row['complete'] == 'Y' and (k, text) in accepted
                if (group == 'complete') != passing or ('without' in group and '/' in text):
                    continue
                for a, b in re.findall(r'(?<!\d)(?=(\d{3})-(\d{3})(?!\d))', text):
                    if {a, b}.isdisjoint({'000', '999'}):
                        pairs_by_design[text, b].add(a)
        for target in [True, False]:
            groups = [v for (_, b), v in pairs_by_design.items() if (b == CHEVRON) == target]
            hits = sum(bool(v & STROKES) for v in groups)
            yield [group, '480' if target else 'other', hits, len(groups), round(hits / len(groups), 5) if groups else None]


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

    pieces = manual('inventory')
    ledger = list(register(pieces, fields))
    table('ledger', 'item reg figure area square level mark prongs key object text grade figure21 item21 '
          'area21 level21 prongs21 differing_columns width_cm width21_cm note', ledger)
    table('bases', 'screen known bases mode chevrons prongs hits_using_mode hits_best_base '
          'same_chevron_base chevron_pairs at_least subsets same_base_like_mark like_pairs '
          'same_base_unlike_mark unlike_pairs', base_tests(pieces, ledger))
    table('widths', 'plate_group marks n min_cm median_cm max_cm items', sizes(ledger))
    table('triples', 'screen design fields keys sites media profiles site_list classes key_list objects',
          group_table(clean, fields))
    table('witnesses', 'key object site class type material symbol grade field whole contains all_fields '
          'excavation_as_catalogued', witnesses(clean, fields, cat))
    table('order', 'query test fields designs sites keys', order_tests(clean))
    table('neighbours', 'screen code single designs proportion higher_than_480 equal_to_480',
          chevron_tests(clean))
    table('chevrons', 'screen key id object site type grade text previous single all_fields catalogue_text',
          chevrons(fields, cat, clean))
    table('coverage', 'screen unit draws_from_pool sites at_least total fraction', coverage(clean))
    table('followup', 'screen code single design_sign_pairs proportion', follow_up(fields, clean))
    print('Checked ten tables for Study 113.')


if __name__ == '__main__':
    main()
