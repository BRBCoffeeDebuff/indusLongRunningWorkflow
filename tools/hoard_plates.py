"""Compare published blade silhouettes, without using inscription shapes."""
import argparse
import csv
import io
from functools import lru_cache
from hashlib import sha256
from pathlib import Path

from recount import STUDIES
from plate_match import HASHES

ROOT = STUDIES / "115-hoard"


@lru_cache(None)
def pixels(file, page, height):
    import fitz
    import numpy as np

    with fitz.open(file) as doc:
        p = doc[page - 1]
        scale = height / p.rect.height
        image = p.get_pixmap(matrix=fitz.Matrix(scale, scale), colorspace=fitz.csGRAY)
    return np.frombuffer(image.samples, dtype=np.uint8).reshape(image.height, image.width)


def profile(page, box, delta):
    """Outer ink relative to the page. Use the median of three adjacent rows."""
    import numpy as np

    left, right, tip, end = (int(box[k]) for k in ('left','right','tip','end'))
    along = np.arange(4,97)
    bounds = []
    for fraction in along:
        y = round(tip+(end-tip)*fraction/100)
        line = np.median(page[y-1:y+2, left:right], axis=0)
        ink = np.where(line < np.percentile(line, 97)-delta)[0]
        bounds.append([ink[0], ink[-1]] if ink.size else [np.nan, np.nan])
    b = np.array(bounds)/(end-tip)
    center = np.nanmedian(b[along>=85].mean(axis=1))
    return b - center


def scores(files):
    import numpy as np

    for name, hash_expected in zip('VI',HASHES):
        if sha256(files[name].read_bytes()).hexdigest() != hash_expected:
            raise ValueError('Unexpected PDF edition for '+name)
    with (ROOT/'windows.csv').open() as f:
        windows = list(csv.DictReader(f))
    for threshold in (20, 30, 40):
        curves = {r['item']: profile(pixels(files[r['file']],int(r['page']),int(r['height'])), r, threshold)
                  for r in windows if r['item'] != 'drawing'}
        for photo in ('H-380','H-381'):
            a = curves[photo]
            for k, b in curves.items():
                if k.startswith('H-'):
                    continue
                usable = np.isfinite(a+b).all(axis=1)
                edges = np.mean(abs((a-b)[usable]))*100
                widths = np.mean(abs(np.diff(a-b,axis=1)[usable]))*100
                yield [threshold,photo,k,sum(usable),round(edges,4),round(widths,4)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('vats',type=Path)
    parser.add_argument('india',type=Path)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    output = io.StringIO()
    w = csv.writer(output,lineterminator='\n')
    w.writerow('contrast photo plate_item rows edge_error_pct width_error_pct'.split())
    w.writerows(scores({'V':args.vats,'I':args.india}))
    dest = ROOT/'outlines.csv'
    if args.write:
        dest.write_text(output.getvalue())
    elif output.getvalue() != dest.read_text():
        raise ValueError('Blade measurements differ')
    print('Checked blade outlines.')


if __name__ == '__main__':
    main()
