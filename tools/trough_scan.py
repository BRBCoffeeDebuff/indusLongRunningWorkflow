"""Optional pixel check of Study 138's boxes. Needs Pillow and pdftoppm."""
import argparse
import csv
import io
import subprocess
from pathlib import Path

from PIL import Image
from trough import OUT


def component(img, rect, limit=185):
    """Bounding box of the largest four-connected dark patch, in page pixels."""
    left, top, right, bottom = rect
    patch = img.crop(rect).convert('L')
    width = right - left
    pixels = {i for i, value in enumerate(patch.tobytes()) if value < limit}
    largest = []
    while pixels:
        found = [pixels.pop()]
        for val in found:
            for n in (val - width, val + width, val - 1, val + 1):
                if n in pixels and (abs(n - val) == width or n // width == val // width):
                    pixels.remove(n)
                    found.append(n)
        if len(found) > len(largest):
            largest = found
    if not largest:
        raise ValueError('Empty patch')
    xs = [i % width for i in largest]
    return left + min(xs), top + min(largest) // width, left + max(xs) + 1, top + max(largest) // width + 1


def scan(pdf):
    pages = {}
    with (OUT / 'boxes.csv').open() as f:
        for row in csv.DictReader(f):
            p = row['page']
            if p not in pages:
                raw = subprocess.check_output(['pdftoppm', '-f', p, '-l', p, '-singlefile',
                                               '-gray', '-scale-to', '1500', '-png', str(pdf)])
                pages[p] = Image.open(io.BytesIO(raw))
            sides = 'left top right bottom'.split()
            actual = component(pages[p], tuple(int(row['crop_' + x]) for x in sides))
            expected = tuple(int(row[x]) for x in sides)
            if actual != expected:
                raise ValueError((row['object'], actual, expected))
            print(row['object'], actual)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('pdf', type=Path)
    scan(parser.parse_args().pdf)
