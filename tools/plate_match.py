"""Study 111. Compare the interiors of two faces across published plates."""
import argparse
import csv
import hashlib
import io
from pathlib import Path

from layers import ROOT, manual

HASHES = [
    "ab14c5c3a25588d3178789f83ae724eecf7cd873fb28c0a2c639a4dee21b8b18",
    "47a4da4227cfb7baa56d6a561e25797225499d0ec54f5a702a82c67ab4746d4d",
    "727132579a485ee626e48a64c663148a85fbc0811fb523818fd615231f8a327d",
]


def plates(files):
    import fitz
    import numpy as np
    from PIL import Image

    for path, expected in zip(files, HASHES, strict=True):
        with path.open("rb") as raw:
            digest = hashlib.sha256()
            for block in iter(lambda: raw.read(1048576), b""):
                digest.update(block)
            if digest.hexdigest() != expected:
                raise ValueError(f"Different PDF edition at {path}")
    pages = {}
    for r in manual("windows"):
        idx = {"p": 0, "i": 1, "c": 2}[r["source"][0]]
        page = int(r["pdf_page"])
        if (idx, page) not in pages:
            with fitz.open(files[idx]) as doc:
                p = doc[page - 1]
                scale = 2400 / p.rect.width
                pix = p.get_pixmap(matrix=fitz.Matrix(scale, scale))
                pages[idx, page] = Image.frombytes("RGB", (pix.width, pix.height), pix.samples).convert("L")
        views = []
        for side in "ab":
            box = tuple(int(r[side + k]) for k in ("x0", "y0", "x1", "y1"))
            v = pages[idx, page].crop(box).resize((80, 50), Image.Resampling.LANCZOS)
            views.append(np.array(v, dtype=float))
        yield r["sample"], views


def score(reference, other, shift):
    import numpy as np

    a = reference[5:45, 8:72].flatten()
    a -= a.mean()
    best = -1
    for dx in range(-shift, shift + 1):
        for dy in range(-shift, shift + 1):
            b = other[5+dy:45+dy, 8+dx:72+dx].flatten()
            b -= b.mean()
            best = max(best, (a @ b) / np.sqrt((a @ a) * (b @ b)))
    return best


def rows(images):
    for name, views in images.items():
        if not name.startswith("Vats"):
            continue
        for shift in (0, 4):
            matches = []
            for sample, target in images.items():
                if sample.startswith("H-"):
                    a, b = (score(x, y, shift) for x, y in zip(views, target, strict=True))
                    matches.append(((a+b)/2, a, b, sample))
            for rank, (mean, a, b, sample) in enumerate(sorted(matches, reverse=True), 1):
                yield [name, shift, sample, rank, round(a, 4), round(b, 4), round(mean, 4)]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("files", type=Path, nargs=3, metavar="PDF", help="Vats II, CISI I, CISI II in this order")
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow("source shift candidate rank face_A face_B average".split())
    w.writerows(rows(dict(plates(args.files))))
    dest = ROOT / "photographs.csv"
    if args.write:
        dest.write_text(out.getvalue(), encoding="utf8")
    elif dest.read_text(encoding="utf8") != out.getvalue():
        raise ValueError("Plate scores differ")
    print("Checked two plate comparisons for Study 111.")


if __name__ == "__main__":
    main()
