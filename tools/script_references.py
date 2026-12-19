"""Build the Egyptian and Tamil reference tables and test reciprocal shape matches."""
import argparse
import csv
import hashlib
import io
import urllib.request
import zipfile
from collections import defaultdict
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / 'graph' / 'scripts'
FONTS = {'Tamil Supplement': 'NotoSansTamilSupplement-Regular.ttf',
         'Tamil-Brahmi': 'NotoSansBrahmi-Regular.ttf'}
# A functional correspondence between encoded signs, not an assertion of graphic identity.
OLD_TAMIL = {
    0x11035: 0x0BB4, 0x11036: 0x0BB1, 0x11037: 0x0BA9, 0x11070: 0x0BCD,
    0x11071: 0x0B8E, 0x11072: 0x0B92, 0x11073: 0x0BC6, 0x11074: 0x0BCA, 0x11075: 0x0BB3,
}


def inputs(folder, fetch):
    if fetch:
        folder.mkdir(exist_ok=True, parents=True)
    with (OUT / 'inputs.csv').open(encoding='utf-8') as f:
        for item in csv.DictReader(f):
            path = folder / item['file']
            if not path.exists() and fetch:
                with urllib.request.urlopen(item['url'], timeout=120) as resp:
                    data = resp.read()
                if hashlib.sha256(data).hexdigest() != item['sha256']:
                    raise ValueError('Download mismatch for ' + path.name)
                path.write_bytes(data)
            if hashlib.sha256(path.read_bytes()).hexdigest() != item['sha256']:
                raise ValueError('Input mismatch for ' + path.name)


def unicode_id(cp):
    return f'U+{cp:04X}'


def references(folder):
    extra = defaultdict(dict)
    for line in (folder / 'Unikemet.txt').read_text(encoding='utf-8').splitlines():
        if line.startswith('U+'):
            cp, tag, value = line.split('\t')
            extra[cp][tag] = value
    for line in (folder / 'UnicodeData.txt').read_text(encoding='utf-8').splitlines():
        fields = line.split(';')
        cp, name, category = int(fields[0], 16), fields[1], fields[2]
        uid = unicode_id(cp)
        if 0x13000 <= cp <= 0x1342F:
            script = 'Egyptian'
            if extra[uid]['kEH_UniK'] != name.split()[-1]:
                raise ValueError('Egyptian sign ID mismatch at ' + uid)
        elif 0x0B80 <= cp <= 0x0BFF:
            script = 'Tamil'
        elif 0x11FC0 <= cp <= 0x11FFF:
            script = 'Tamil Supplement'
        elif cp in OLD_TAMIL:
            script = 'Tamil-Brahmi'
        else:
            continue
        yield dict(script=script, unicode=uid, glyph=chr(cp), name=name, category=category,
                   numeric_value=fields[8], tamil_counterpart=unicode_id(OLD_TAMIL[cp]) if cp in OLD_TAMIL else '',
                   **{tag: extra[uid].get(tag, '') for tag in
                      ('kEH_UniK', 'kEH_Core', 'kEH_Desc', 'kEH_Func', 'kEH_FVal')})


def compare(folder, refs):
    import numpy as np
    from PIL import ImageFont
    from visual_transfer import feature, images

    with zipfile.ZipFile(folder / 'indus.zip') as z:
        codes = sorted(Path(p).name[1:4] for p in z.namelist() if '/icit/full/S' in p and p.endswith('.jpg'))
    if len(codes) != 715 or len(set(codes)) != 715:
        raise ValueError('Unexpected Indus inventory')
    x = np.array(list(images(folder, codes)))
    standalone = [r for r in refs if r['script'] != 'Egyptian' and not r['category'].startswith('M')]

    def masks(style, size):
        paths = dict(FONTS, Tamil='Noto' + style + 'Tamil[wdth,wght].ttf')
        fonts = {k: ImageFont.truetype(str(folder / v), size=size, layout_engine=ImageFont.Layout.BASIC)
                 for k, v in paths.items()}
        for r in standalone:
            font = fonts[r['script']]
            g = font.getmask(r['glyph'], mode='L')
            if bytes(g) == bytes(font.getmask(chr(0x10ffff), mode='L')):
                raise ValueError('Missing glyph ' + r['unicode'])
            yield feature(np.array(g, dtype=np.uint8).reshape(g.size[::-1]))

    variants = [np.array(list(masks(style, size))) for style, size in [('Sans', 192), ('Serif', 144)]]
    for direction, matrix in [('upright', x), ('reflected', x.reshape(-1, 64, 64)[:, :, ::-1].reshape(x.shape))]:
        scores = [matrix @ glyphs.T for glyphs in variants]
        forward = [s.argmax(axis=1) for s in scores]
        reverse = [s.argmax(axis=0) for s in scores]
        for i, code in enumerate(codes):
            a, b = (f[i] for f in forward)
            keep = a == b and reverse[0][a] == reverse[1][b] == i
            yield dict(orientation=direction, indus=code, first=standalone[a]['unicode'],
                       cosine_first=f'{scores[0][i,a]:.5f}', second=standalone[b]['unicode'],
                       cosine_second=f'{scores[1][i,b]:.5f}', reciprocal_both=int(keep))


def save(name, rows, write):
    buf = io.StringIO()
    # Preserve even trailing spaces inside original Unicode field values.
    quoting = csv.QUOTE_ALL if name == 'glyphs.csv' else csv.QUOTE_MINIMAL
    writer = csv.DictWriter(buf, list(rows[0]), lineterminator='\n', quoting=quoting)
    writer.writeheader()
    writer.writerows(rows)
    path = OUT / name
    data = buf.getvalue().encode('utf-8')
    if write:
        path.write_bytes(data)
    if data != path.read_bytes():
        raise ValueError('Different results in ' + name)
    print(name, len(rows))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('folder', type=Path)
    p.add_argument('--fetch', action='store_true')
    p.add_argument('--write', action='store_true')
    args = p.parse_args()
    inputs(args.folder, args.fetch)
    refs = list(references(args.folder))
    scores = list(compare(args.folder, refs))
    save('glyphs.csv', refs, args.write)
    save('scores.csv', scores, args.write)
    for direction in ['upright', 'reflected']:
        print(direction, sum(r['reciprocal_both'] for r in scores if r['orientation'] == direction))


if __name__ == '__main__':
    main()
