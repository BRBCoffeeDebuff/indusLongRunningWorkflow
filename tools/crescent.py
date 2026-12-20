"""Study 149. Compare reverse devices, format and held-out main inscriptions."""
from collections import Counter, defaultdict
import argparse
import csv
import io
import re

from crossing import ROOT, join, read

DEST = ROOT / 'docs/studies/149-crescent'
NO_IMAGE = {'', '-', 'None', '?', 'Unknown'}


def copper(r):
    return (r['site'], r['type'].split(':')[0], r['material']) == ('Mohenjo-daro', 'TAB', 'Copper')


def faces(fields, cat, clean):
    counts = Counter(r['excavation'] for r in cat.values() if copper(r) and r['excavation'])
    single = defaultdict(list)
    for seq, k, *_ in clean:
        if len(seq) == 1:
            single[k].append(seq[0])
    for seq, k, *_ in clean:
        r = fields[k][0]
        if not copper(r) or len(seq) < 3:
            continue
        obj = cat.get(k, {})
        code = obj.get('excavation', '')
        shared = counts[code] > 1
        rebuilt = 'reconstruct' in obj.get('notes', '').lower()
        image = r['symbol'] if r['symbol'] not in NO_IMAGE else ''
        sign = single[k][0] if len(fields[k]) == 2 and len(single[k]) == 1 else ''
        mode = 'both' if image and sign else 'image' if image else 'sign' if sign else 'unknown'
        label = r['cisi']
        n = int(label[2:]) if re.fullmatch(r'M-\d+', label) else 0
        volume = 'I' if 500 <= n <= 608 else 'II' if 1400 <= n < 1600 else 'other'
        a, b = sorted(float(r[x+'(mm)'] or 0) for x in ('horizontal', 'vertical'))
        intact = r['preservation'] == 'complete'
        yield dict(tablet_key=k, cisi=label, volume=volume, line=join(seq), mode=mode,
                   motif=r['symbol'], reverse_sign=sign, short_mm=a, long_mm=b, ratio=b/a if a else '',
                   excavation=code, shared=int(shared), reconstructed=int(rebuilt),
                   preservation=r['preservation'], grade=r['condition'],
                   strict=int(intact and not shared and not rebuilt))


def bridges(rows):
    groups = defaultdict(list)
    for r in rows:
        if r['mode'] in ('sign', 'image'):
            groups[r['line']].append(r)
    return {line: group for line, group in sorted(groups.items())
            if len({r['mode'] for r in group}) == 2}


def bridge_table(rows):
    for selection, subset in [('all', rows), ('strict', [r for r in rows if r['strict']]),
                              ('named', [r for r in rows if r['motif'] not in ('Othr', 'Comp')])]:
        for line, group in bridges(subset).items():
            img = [r for r in group if r['mode'] == 'image']
            sgn = [r for r in group if r['mode'] == 'sign']
            yield (selection, line, len(img), join(sorted({r['motif'] for r in img})),
                   join(r['tablet_key'] for r in img), len(sgn),
                   join(sorted({r['reverse_sign'] for r in sgn})), join(r['tablet_key'] for r in sgn))


def transfer(rows):
    """Test recurrence across exact lines, and Mackay's grouping of nos. 1 and 11."""
    alternate = next(r['line'] for r in rows if r['cisi'] == 'M-547')
    for selection, subset in [('all', rows), ('strict', [r for r in rows if r['strict']]),
                              ('mackay', [dict(r, line=alternate) if r['cisi'] == 'M-2053' else r
                                          for r in rows])]:
        by_sign = defaultdict(dict)
        for line, group in bridges(subset).items():
            motifs = {r['motif'] for r in group if r['mode'] == 'image'}
            for r in group:
                if r['mode'] == 'sign':
                    by_sign[r['reverse_sign']][line] = motifs
        for sign, lines in sorted(by_sign.items()):
            for line, motifs in sorted(lines.items()):
                other = set().union(*(m for l,m in lines.items() if l != line))
                yield (selection, sign, line, join(sorted(motifs)), len(lines)-1,
                       join(sorted(other)), join(sorted(other & motifs)))


def predict(ratio, cutoff):
    return 'sign' if ratio >= cutoff else 'image'


def learn(training):
    """Midpoints including two constant classifiers. Lowest threshold wins ties."""
    values = sorted({r['ratio'] for r in training})
    choices = [values[0]] + [(a+b)/2 for a, b in zip(values, values[1:])] + [values[-1]+1]
    return max(choices, key=lambda c: sum(predict(r['ratio'], c) == r['mode'] for r in training))


def score(samples):
    predictions, scores = [], []
    for selection, rows in samples.items():
        for line in sorted({r['line'] for r in rows}):
            training = [r for r in rows if r['line'] != line]
            threshold = learn(training)
            majority = 'sign' if sum(r['mode'] == 'sign' for r in training)*2 > len(training) else 'image'
            for r in rows:
                if r['line'] == line:
                    ratio = r['ratio']
                    predictions.append((selection, line, r['tablet_key'], r['cisi'], r['volume'], ratio,
                                        r['mode'], majority, threshold, predict(ratio, threshold),
                                        *(predict(ratio, c) for c in (1.6, 1.75, 1.9))))
        for v in ['all', 'I', 'II', 'other']:
            p = [r for r in predictions if r[0] == selection and (v == 'all' or r[4] == v)]
            if p:
                scores.append((selection, v, len({r[1] for r in p}), len(p), sum(r[6]=='sign' for r in p),
                               *(sum(r[6] == r[i] for r in p) for i in (7, 9, 10, 11, 12))))
    return predictions, scores


def tables(folder):
    fields, cat, clean = read(folder)
    rows = list(faces(fields, cat, clean))
    yield 'faces', ' '.join(rows[0]), [tuple(r.values()) for r in rows]
    yield 'bridges', 'selection line images motifs image_keys signs codes sign_keys', list(bridge_table(rows))
    yield 'transfer', 'selection code line motifs other_lines other_motifs overlap', list(transfer(rows))
    matched = [r for line, group in bridges(rows).items() if len(line.split()) == 7
               for r in group if r['ratio']]
    samples = dict(all=matched, strict=[r for r in matched if r['strict']],
                   identified=[r for r in matched if r['strict'] and r['excavation']],
                   named=[r for r in matched if r['motif'] not in ('Othr', 'Comp')],
                   alternate=[dict(r, ratio=1.3/.6) if r['cisi']=='M-604' else r for r in matched])
    p, s = score(samples)
    yield 'predictions', 'selection held_out tablet_key cisi volume ratio mode majority threshold learned at160 at175 at190', p
    yield 'scores', 'selection volume lines measured signs majority learned at160 at175 at190', s
    # Exploratory extension after inspecting errors on the three shared lines.
    main = {r['line'] for r in matched}
    outside = []
    for r in rows:
        if r['line'] not in main and r['ratio'] and r['mode'] in ('sign', 'image'):
            prediction = predict(r['ratio'], 1.75)
            outside.append((r['tablet_key'], r['cisi'], r['line'], len(r['line'].split()),
                            r['ratio'], r['mode'], prediction, int(prediction == r['mode'])))
    yield 'outside', 'tablet_key cisi line length ratio mode predicted correct', outside
    device = {r['reverse_sign'] for group in bridges(rows).values() for r in group if r['reverse_sign']}
    evidence = []
    for k, items in sorted(fields.items()):
        for r in items:
            for code in sorted((device | {'923'}) & set(re.findall(r'\d{3}', r['text']))):
                obj = cat.get(k, {})
                evidence.append((code, r['id'], k, r['cisi'], r['site'], r['material'], r['type'],
                                 r['symbol'], r['text'], r['complete'], r['condition'],
                                 obj.get('excavation',''), obj.get('notes', '')))
    yield 'occurrences', 'code field_id tablet_key cisi site material type motif field complete grade excavation notes', evidence
    lines = defaultdict(set)
    for seq, k, *_ in clean:
        if copper(fields[k][0]):
            lines[k].add(join(seq))
    added = []
    for k, items in sorted(fields.items()):
        if not copper(items[0]):
            continue
        for r in items:
            if '/' in r['text'] and re.fullmatch(r'\+[\d/-]+\+', r['text']):
                pair = [line.replace('-', ' ') for line in r['text'].strip('+').split('/')]
                for line in pair:
                    if {'000','999'} & set(line.split()):
                        continue
                    same = [i for i in sorted(lines) if k != i and line in lines[i]]
                    added.append((k, r['cisi'], r['text'], line, join(same),
                                  join(i for i in same if len(fields[i]) == 1),
                                  join(i for i in same if set(pair) <= lines[i])))
    yield 'additions', 'tablet_key cisi raw line matches single_field full_pair', added


def render(table):
    name, columns, rows = table
    out = io.StringIO()
    writer = csv.writer(out, lineterminator='\n')
    writer.writerow(columns.split())
    for row in rows:
        assert len(row) == len(columns.split())
        writer.writerow([round(v, 6) if isinstance(v, float) else v for v in row])
    return DEST / (name+'.csv'), out.getvalue().encode()


def figure(table):
    """Plot published dimensions at a common scale, without reconstructing marks."""
    _, names, rows = table
    f = {row[0]: dict(zip(names.split(), row, strict=True)) for row in rows}
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 674" width="900" height="674" role="img" aria-labelledby="t d">',
             '<title id="t">Copper tablets with matching main inscriptions</title>',
             '<desc id="d">Three seven-sign lines are on broad tablets with pictures and strips with single signs. For the three-sign line both tablets are nearly square. All outlines use four pixels per millimetre.</desc>',
             '<rect width="900" height="674" fill="#fbfaf6"/>',
             '<g font-family="DejaVu Sans, sans-serif" fill="#203438">']

    def text(x, y, label, size=16, bold=400, align='start', color='#203438'):
        parts.append(f'<text x="{x}" y="{y}" text-anchor="{align}" font-size="{size}" '
                     f'font-weight="{bold}" fill="{color}">{label}</text>')

    text(28, 34, 'The same line on two kinds of copper tablet', 25, 700)
    text(28, 62, 'Each row compares two records at the same scale. The labels describe the opposite face.', 16)
    text(28, 101, 'MAIN INSCRIPTION', 14, 700)
    text(470, 101, 'PICTURE', 14, 700, 'middle', '#924420')
    text(748, 101, 'SINGLE SIGN', 14, 700, 'middle', '#145957')
    for i, (a,b,name) in enumerate([(3006,3058,'Hare'),(3052,2287,'Archer'),
                                    (3019,3792,'Possible goat'),(2522,2992,'Rhinoceros')]):
        assert f[a]['line'] == f[b]['line'] and f[a]['mode']=='image' and f[b]['mode']=='sign'
        y = 178 + i*135
        parts.append(f'<path d="M28 {y-66}H872" stroke="#ccd5d0"/>')
        text(28, y-7, f"{len(f[a]['line'].split())} signs", 17, 700)
        text(28, y+20, f[a]['line'], 17)
        for k, x, fill, border, label in [(a,470,'#f3d6bd','#924420',name),
                                          (b,748,'#c7e3df','#145957',f[b]['reverse_sign'])]:
            r = f[k]
            w, h = r['long_mm'], r['short_mm']
            parts.append(f'<rect x="{x-2*w:g}" y="{y-2*h:g}" width="{4*w:g}" height="{4*h:g}" '
                         f'fill="{fill}" stroke="{border}" stroke-width="1.5"/>')
            text(x, y-6, r['cisi'] if k!=2522 else 'VS 3500', 15, 700, 'middle',border)
            text(x-2*w-13, y-4, f'{w:g} ×', 14, 400, 'end')
            text(x-2*w-13, y+15, f'{h:g}', 14, 400, 'end')
            text(x, y+14, label, 14, 400, 'middle', border)
    text(28, 662, 'Dimensions in millimetres. Mackay tentatively identified the animal on M-547 as a goat.', 15)
    return DEST / 'format.svg', ('\n'.join(parts+['</g>', '</svg>', ''])).encode()


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    results = list(tables(ROOT / 'data'))
    for path, content in [*map(render, results), figure(results[0])]:
        if args.write:
            path.write_bytes(content)
        elif content != path.read_bytes():
            raise SystemExit('Mismatch in '+path.name)
        print(path.name, len(content), 'bytes')
