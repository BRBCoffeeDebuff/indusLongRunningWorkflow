"""Measure alignment of independently cropped Harappa tablet plates, study 99."""
import argparse
import csv
import hashlib
import io
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates

OUT = Path(__file__).resolve().parents[1] / "docs/studies/099-size"


def interiors(folder):
    images = {}
    with (OUT / "scans.csv").open() as src:
        for rec in csv.DictReader(src):
            name = rec["scan"]
            data = (folder / (name + ".jpg")).read_bytes()
            if hashlib.sha256(data).hexdigest() != rec["sha256"]:
                raise ValueError(f"Check scan {name} against scans.csv")
            images[name] = Image.open(io.BytesIO(data)).convert("L")
    results = {}
    with (OUT / "windows.csv").open() as src:
        for r in csv.DictReader(src):
            coords = tuple(int(r[f]) for f in ("x0", "y0", "x1", "y1"))
            thumb = images[r["scan"]].crop(coords).resize((80, 48), Image.Resampling.LANCZOS)
            a = np.asarray(thumb, dtype=float)
            results[r["plate"], r["side"]] = gaussian_filter(a, 1.25) - gaussian_filter(a, 5.0)
    return results


def normalize(a):
    a = a - a.mean(axis=-1, keepdims=True)
    return a / np.sqrt(np.sum(a*a, axis=-1, keepdims=True))


@lru_cache(None)
def coordinates(radius):
    y, x = np.mgrid[-23.5:24:2, -39.5:40:2]
    inside = (y/24)**2 + (x/40)**2 <= radius**2
    y, x = y[inside], x[inside]
    offsets = np.array(list(product((-4, 0, 4), (-2, 0, 2), (-5, 0, 5), (.95, 1., 1.05))))
    dx, dy, angle, scale = offsets.T[:, :, None]
    c = scale*np.cos(np.radians(angle))
    s = scale*np.sin(np.radians(angle))
    return (y+23.5, x+39.5), (s*x+c*y+23.5+dy, c*x-s*y+39.5+dx), offsets


def compare(a, b, radius):
    # Average the optimal correlation in the two directions of registration.
    base, shifted, _ = coordinates(radius)
    def best(source, target):
        u = normalize(map_coordinates(source, base, order=1))
        v = normalize(map_coordinates(target, shifted, order=1))
        return np.sum(u*v, axis=1).max()
    return (best(a, b) + best(b, a)) / 2


def stats(images):
    names = sorted({i for i, _ in images})
    for radius in (.8, .65):
        for i, j in combinations(names, 2):
            for k in ("A", "B"):
                a, b = images[i, k], images[j, k]
                direct = compare(a, b, radius)
                reverse = compare(a, b[:, ::-1], radius)
                yield [radius, i, j, k, f"{direct:.4f}", f"{reverse:.4f}",
                       "direct" if direct > reverse else "reflected", f"{max(direct,reverse):.4f}"]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow("radius first second side direct reflected best_alignment score".split())
    writer.writerows(stats(interiors(args.folder)))
    target = OUT / "alignment.csv"
    if args.write:
        target.write_text(buf.getvalue())
    if buf.getvalue() != target.read_text():
        raise ValueError("Check plate alignments")
    print("Verified alignments")


if __name__ == "__main__":
    main()
