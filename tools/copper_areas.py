"""Study 148. Test spatial concentration without treating a repeated key as a find."""
import argparse
from collections import Counter, defaultdict
import csv
from io import StringIO
from math import comb
from pathlib import Path
import re

from boundaries import read

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs/studies/148-register'
ANIMALS = ('Elep','Hare','Bull','Bull1:W','Buff','Goat:8','Gaur','Rhin','Tigr')


def prefix(value):
    hit = re.match(r'^(DK|HR|VS|SD|L|MN)', value)
    return hit[1] if hit else ''


def concentration(areas, group):
    """Conditional probability of at least this many same-area pairs.

    Count every subset of the given size from the pooled records once.
    """
    n = sum(group.values())
    total = sum(areas.values())
    score = sum(comb(v, 2) for v in group.values())
    counts = Counter({(0, 0): 1})
    for size in areas.values():
        more = Counter()
        for (drawn, value), weight in counts.items():
            for k in range(min(size, n-drawn)+1):
                more[drawn+k, value+comb(k, 2)] += weight * comb(size, k)
        counts = more
    ways = comb(total, n)
    assert sum(w for (i, _), w in counts.items() if i == n) == ways
    extreme = sum(w for (i, v), w in counts.items() if i == n and v >= score)
    mean = comb(n, 2) * sum(comb(v, 2) for v in areas.values()) / comb(total, 2)
    return score, comb(n, 2), round(mean, 3), round(extreme/ways, 6)


def tables(folder):
    fields, cat, _ = read(folder)
    copper = {k:r for k, r in cat.items() if r['site']=='Mohenjo-daro'
              and r['type'].split(':')[0]=='TAB' and r['material']=='Copper'}
    codes = Counter(r['excavation'] for r in copper.values() if r['excavation'])
    samples = defaultdict(dict)
    output = []
    for k, r in sorted(copper.items()):
        area, obj, motif = r['area'], r['excavation'], r['symbol']
        p = prefix(obj)
        single = bool(obj and codes[obj]==1)
        agree = bool(area and p == area and single)
        status = 'shared' if obj and not single else 'missing' if not obj else 'single'
        output.append((k, r['cisi'].strip('< '), obj, status, area, p, int(agree), motif,
                       r['m77id'], r['text_condition'], r['text_code'], len(fields.get(k, []))))
        for name, keep, where in (
            ('reported', bool(area), area),
            ('prefix', bool(p), p),
            ('agreement', agree, area),
            ('animals_only', agree and motif in ANIMALS, area),
            ('omit_disputed', agree and k not in {3747,5043}, area),
        ):
            if keep:
                samples[name][k] = where
    yield 'inventory', 'catalogue_key cisi field field_status area prefix agreement motif m77 condition js_text field_rows', output
    results = []
    for name, assigned in sorted(samples.items()):
        pool = Counter(assigned.values())
        for tag in ANIMALS:
            subset = Counter(x for k, x in assigned.items() if copper[k]['symbol']==tag)
            if sum(subset.values()) >= 2:
                results.append((name, tag, len(assigned), pool['DK'], sum(subset.values()),
                                ' '.join(f'{k}={v}' for k, v in sorted(subset.items())),
                                *concentration(pool, subset)))
    yield 'areas', 'rule motif pool dk members distribution same pairs expected_same tail', results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    for name, columns, data in tables(ROOT/'data'):
        buf = StringIO()
        out = csv.writer(buf, lineterminator='\n')
        out.writerow(columns.split())
        out.writerows(data)
        path = OUT / (name+'.csv')
        content = buf.getvalue().encode()
        if args.write:
            path.write_bytes(content)
        if content != path.read_bytes():
            raise ValueError(path)
        print(name, len(data))


if __name__ == '__main__':
    main()
