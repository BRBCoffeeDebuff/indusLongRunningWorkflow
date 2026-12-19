"""Optional Study 136 check with Pillow. Pass the full n289 and n299 plate JPEGs."""
import argparse
from pathlib import Path

from fourth import OUT, manual


def verify(first, second):
    from PIL import Image

    profiles = manual('profiles')
    with Image.open(first) as a, Image.open(second) as b:
        if (a.size, b.size) != ((4838, 6922), (4808, 6896)):
            raise ValueError('Use the native scans. See docs/methods.md')
        for row in manual('rods'):
            name = row['plate_id']
            page = {'CXXXVIII': a, 'CXLIII': b}[row['plate']]
            crop = page.crop(tuple(int(row[k]) for k in ('left', 'top', 'right', 'bottom'))).convert('L')
            with Image.open(OUT / (name + '.png')) as saved:
                if crop.size != saved.size or crop.tobytes() != saved.tobytes():
                    raise ValueError('Image mismatch ' + name)
            for t in range(2, 9):
                x = crop.width * t // 10
                expected = ','.join(str(crop.getpixel((x, y))) for y in range(crop.height))
                entry, = (r for r in profiles if r['plate_id'] == name and int(r['tenths']) == t)
                if int(entry['x']) != x or entry['greys'] != expected:
                    raise ValueError('Grey levels differ ' + name)
            print(name, 'verified')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plate289', type=Path)
    parser.add_argument('plate299', type=Path)
    args = parser.parse_args()
    verify(args.plate289, args.plate299)
