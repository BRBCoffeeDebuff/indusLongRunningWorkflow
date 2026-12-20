"""Study 147. Compare counts beside and on the reverse of a recurring group."""
import argparse
from collections import Counter, defaultdict
from itertools import combinations, product
import re
import csv
import io
from pathlib import Path

from boundaries import read

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'docs/studies/147-crossing'
STEM = ('740', '390', '590')
LONG = tuple(f'{i:03}' for i in range(31, 40))
SHORT = tuple(f'{i:03}' for i in range(1, 10))
FOCUS = (1057, 1633, 1705, 1741, 4071, 376, 3967, 2081, 2116, 2118,
         2416, 2924, 2925, 2926, 2927, 3359, 2088, 2448, 3351, 3696, 56, 57, 117, 609, 1732, 467, 2987, 2988,
         2488, 4026, 3001, 3002, 3003, 3004, 3516, 1112, 2649, 1510, 2662)


def join(values):
    return ' '.join(map(str, values))


def groups(seq):
    return {seq[i:i+3] for i in range(len(seq) - 2)}


def datasets(fields, clean, strict):
    """Separate reverse pairs and potential inline matches before looking at stroke number."""
    harappa, outside = defaultdict(set), defaultdict(set)
    for seq, key, site, carrier, condition in clean:
        if not allowed(condition, strict):
            continue
        if site == 'Harappa' and carrier == 'TAB':
            harappa[key].add(seq)
        elif site not in {'Harappa', 'Unknown', '-', ''}:
            outside[(site, seq)].add(key)
    paired = defaultdict(set)
    for key, lines in harappa.items():
        if len(fields[key]) != 2 or len(lines) != 2:
            continue
        short, text = sorted(lines, key=len)
        if len(short) == 2 and '700' in short and len(text) >= 3:
            stroke = short[1] if short[0] == '700' else short[0]
            if stroke in LONG:
                paired[text, stroke].add(key)
    return paired, outside


def carriers(fields, keys):
    return {fields[k][0]['type'].split(':')[0] for k in keys}


def sample(paired):
    result = defaultdict(lambda: defaultdict(set))
    for (text, stroke), keys in paired.items():
        for triple in groups(text):
            result[triple][text, stroke].update(keys)
    return result


def matches(fields, paired, outside, counts, tabs):
    reference = sample(paired)
    hits = []
    for (site, seq), keys in sorted(outside.items()):
        eligible = {k for k in keys if not tabs or 'TAB' in carriers(fields, [k])}
        if not eligible:
            continue
        for i in range(3, len(seq)):
            stem, stroke = seq[i-3:i], seq[i]
            if stem not in reference or stroke not in counts:
                continue
            designs = reference[stem]
            values = sorted({s for _, s in designs})
            agrees = sum(s[-1] == stroke[-1] for _, s in designs)
            hits.append((join(stem), len(designs), join(values),
                         join(sorted(set().union(*designs.values()))),
                         site, join(seq), i + 1, stroke, seq[i+1] if i+1 < len(seq) else 'end',
                         join(sorted(eligible)), join(sorted(carriers(fields, eligible))), agrees))
    return hits


def following(clean, strict, tabs, counts):
    """A line contributes at most one vote to a given count and following sign."""
    by_next = defaultdict(lambda: defaultdict(set))
    for seq, _, _, carrier, condition in clean:
        if STEM in groups(seq) or (tabs and carrier != 'TAB'):
            continue
        if not allowed(condition, strict):
            continue
        for first, second in zip(seq, seq[1:]):
            if first in counts:
                by_next[second][first].add(seq)
    return by_next


def room_code(meta):
    parts = tuple(meta[name].strip() for name in ('area', 'section', 'block', 'house', 'room'))
    if parts[-1].isdecimal() and all(p not in ('', '-', '?', '--') for p in parts):
        return parts


def five_starts(fields, clean, strict, allow_break):
    targets = defaultdict(set)
    for seq, k, site, typ, grade in clean:
        if site == 'Mohenjo-daro' and typ == 'TAB' and len(seq) == 5 and allowed(grade, strict):
            targets[seq].add(k)
    if allow_break:
        for k, rows in fields.items():
            if rows[0]['site'] != 'Mohenjo-daro' or not rows[0]['type'].startswith('TAB'):
                continue
            for row in rows:
                if not allowed(row['condition'], strict):
                    continue
                match = re.fullmatch(r'\+((?:\d{3}-){4}\d{3})(?:-(?:000|999))*[+\[]', row['text'])
                if match and (row['complete'] != 'Y' or '000' in row['text'] or '999' in row['text']):
                    seq = tuple(match[1].split('-'))
                    if not set(seq) & {'000', '999'}:
                        targets[seq].add(k)
    return targets


def allowed(grade, strict):
    return not strict or grade.strip().lower() in {'fair', 'good', 'fine'}


def assemble(first, second, targets, end=False):
    if len(first) < 3 or len(second) < 2:
        return
    for pos in range(len(second)-2 if end else 0, len(second)-1):
        text = first[:3] + second[pos:pos+2]
        if text in targets and all(text != line[i:i+5] for line in (first, second)
                                   for i in range(len(line)-4)):
            yield text, pos+1


def seal_pairs(fields, cat, clean):
    counts, matches, inventory = [], [], []
    for strict in (False, True):
        seals = defaultdict(set)
        for seq, k, site, typ, grade in clean:
            m = cat.get(k)
            if (site == 'Mohenjo-daro' and typ == 'SEAL' and m and room_code(m)
                    and m['shape'] == 'square' and m['material'] == 'Steatite'
                    and allowed(grade, strict)):
                seals[k].add(seq)
                if not strict:
                    inventory.append((k, fields[k][0]['cisi'], *room_code(m), m['depth'], grade, join(seq)))
        pairs = []
        for a, b in combinations(sorted(seals), 2):
            x, y = room_code(cat[a]), room_code(cat[b])
            if x[:2] != y[:2]:
                continue
            try:
                distance = round(abs(float(cat[a]['depth']) - float(cat[b]['depth'])), 4)
            except ValueError:
                distance = None
            pairs.append((a, b, x == y, distance))
        for breaks, ending in [(False, False), (True, False), (False, True)]:
            targets = five_starts(fields, clean, strict, breaks)
            tag = ('fair_plus' if strict else 'all', 'prefix' if breaks else 'complete',
                   'last' if ending else 'any')
            stats = Counter()
            for a, b, same, distance in pairs:
                hits = set()
                for i, j in [(a, b), (b, a)]:
                    for left, right in product(seals[i], seals[j]):
                        for target, pos in assemble(left, right, targets, ending):
                            hits.add((i, j, join(left), join(right), pos, join(target), join(sorted(targets[target]))))
                location = 'same_room' if same else 'other_room'
                for rule, valid in [
                    ('all', True), ('within_1ft', distance is not None and distance <= 1),
                    ('exclude_43', all(room_code(cat[k]) != ('HR','B','8','LXIV','43') for k in (a, b)))]:
                    if valid:
                        stats[location, rule, 'pairs'] += 1
                        stats[location, rule, 'matched'] += int(bool(hits))
                for hit in sorted(hits):
                    matches.append(tag + (location, distance, *hit))
            for place in ['same_room', 'other_room']:
                for rule in ['all', 'within_1ft', 'exclude_43']:
                    counts.append(tag + (place, rule, len(seals), len(targets),
                                         stats[place, rule, 'pairs'], stats[place, rule, 'matched']))
    return dict(
        rooms=('seal_key cisi area section block house room depth condition text', sorted(inventory)),
        assembled=('quality target pair_position location depth_difference first second first_text second_text offset text tablet_keys', matches),
        room_checks=('quality target pair_position location restriction seals target_designs pairs matched', counts))


def transfer(clean, strict):
    # A masked frame is the whole line with one stroke group removed in place.
    by_site = defaultdict(set)
    for seq, _, site, _, grade in clean:
        if site in {'Unknown', '-', ''} or not allowed(grade, strict) or STEM in groups(seq):
            continue
        for i, (stroke, sign) in enumerate(zip(seq, seq[1:])):
            if stroke in LONG:
                frame = seq[:i] + ('_',) + seq[i+1:]
                by_site[site].add((frame, stroke, sign))

    def choose(counts):
        winners = [k for k in counts if counts[k] == max(counts.values())]
        return winners[0] if len(winners) == 1 else ('tie' if winners else 'none')

    for site, test in sorted(by_site.items()):
        blocked = {f for f, _, _ in test}
        training = set().union(*(v for s, v in by_site.items() if s != site))
        local, pooled = defaultdict(Counter), Counter()
        for frame, stroke, sign in training:
            if frame not in blocked:
                local[sign][stroke] += 1
                pooled[stroke] += 1
        for frame, actual, sign in sorted(test):
            yield (site, join(frame), sign, actual, sum(local[sign].values()),
                   choose(local[sign]), sum(pooled.values()), choose(pooled))


def endings(clean, strict):
    for seq in sorted({s for s, _, _, _, grade in clean
                       if allowed(grade, strict) and STEM not in groups(s)}):
        for i in range(1, len(seq)):
            if seq[i-1:i+1] == ('033', '705'):
                tail = seq[i+1:]
                yield (join(seq), i+1, tail[0] if tail else 'end', len(tail))


def motifs(fields, cat, clean):
    """Keep the raw icon codes. A dependence note is distinct from the grade."""
    output = []
    for seq, k, site, typ, grade in clean:
        if typ not in ('SEAL', 'TAB'):
            continue
        for i in range(1, len(seq)):
            if seq[i-1] == '033' and seq[i] in ('705', '706'):
                row = fields[k][0]
                note = cat[k]['notes']
                parent = 'M-527' if 'reconstructed from M-0527' in note else ''
                output.append((k, row['cisi'], site, typ, row['material'], grade,
                               row['symbol'], join(seq), i+1, seq[i], parent))
    return sorted(output)


def normal(value):
    return re.sub('[^A-Za-z0-9]', '', value).upper()


def generate(folder):
    fields, cat, clean = read(folder)
    tables = {}
    objects = []
    for key in FOCUS:
        row, meta = fields[key][0], cat[key]
        if not normal(row['excavation-idno']).startswith(normal(meta['excavation'])):
            # A numeric key collision between the two digital releases.
            assert key == 609
            meta = defaultdict(str)
        objects.append((key, row['cisi'], row['site'], row['excavation-idno'],
                        meta['excavation'], meta['id_no'],
                        meta['m77id'], row['type'], row['material'], row['area-section'],
                        row['block-house'], row['room-grid'], row['depth'], row['condition'],
                        join(r['text'] for r in fields[key]), meta['text_code']))
    tables['objects'] = ('key cisi site excavation_and_plate js_field js_plate m77 type material area block grid depth condition fields js_text', objects)
    pairs, results, linked, following_rows = [], [], [], []
    for strict in (False, True):
        grade = 'fair_plus' if strict else 'all'
        paired, outside = datasets(fields, clean, strict)
        for (text, stroke), keys in sorted(paired.items()):
            pairs.append((grade, join(text), stroke, join(sorted(keys)), join(fields[k][0]['cisi'] for k in sorted(keys))))
        for tabs in (True, False):
            for label, counts in [('long', LONG), ('short', SHORT)]:
                tag = grade, 'tablets' if tabs else 'all', label
                hits = matches(fields, paired, outside, counts, tabs)
                linked.extend(tag + h for h in hits)
                results.append(tag + (len(paired), len(sample(paired)), len(hits), len({h[0] for h in hits}),
                                      sum(h[-1] == h[1] for h in hits), sum(h[0] == join(STEM) for h in hits)))
                controls = following(clean, strict, tabs, counts)
                for sign in sorted(set(controls) | {'700', '705', '706'}):
                    votes = controls[sign]
                    following_rows.append(tag + (sign, len(set().union(*votes.values())),
                                                 *(len(votes[s]) for s in counts)))
    tables['pairs'] = ('quality text stroke keys labels', pairs)
    tables['matches'] = ('quality carriers height triple paired_designs reverse_strokes harappa_keys site text position stroke next_sign keys types agreeing_designs', linked)
    tables['summary'] = ('quality carriers height paired_designs triples inline_hits matched_triples unanimous_matches stem_hits', results)
    tables['following'] = ('quality carriers height sign distinct_lines one two three four five six seven eight nine', following_rows)
    for name, columns, fn in [
        ('transfer', 'site frame following actual training prediction pooled_training pooled_prediction', transfer),
        ('endings', 'line position next_sign remaining', endings),
    ]:
        tables[name] = ('quality ' + columns,
                        [(grade, *r) for grade, strict in [('all', False), ('fair_plus', True)]
                         for r in fn(clean, strict)])
    tables['motifs'] = ('field_key cisi site type material condition symbol text position sign reconstructed_from',
                        motifs(fields, cat, clean))
    tables.update(seal_pairs(fields, cat, clean))
    return tables


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    for name, (columns, rows) in generate(ROOT / 'data').items():
        output = io.StringIO()
        writer = csv.writer(output, lineterminator='\n')
        writer.writerow(columns.split())
        writer.writerows(rows)
        content = output.getvalue().encode('utf-8')
        path = DEST / (name + '.csv')
        if args.write:
            path.write_bytes(content)
        if path.read_bytes() != content:
            raise ValueError(f'Review {path}')
        print(name, len(rows))


if __name__ == '__main__':
    main()
