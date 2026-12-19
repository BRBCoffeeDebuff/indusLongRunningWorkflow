"""Study 100. Single nearest-shape transfer, with the glosses attached after ranking."""
import argparse
import csv
import hashlib
import io
import unicodedata as ud
import urllib.request
import zipfile
from collections import Counter
from itertools import permutations
from pathlib import Path

import numpy as np
from PIL import Image, ImageFont
from scipy.ndimage import gaussian_filter

from recount import load
from sumerian import OUT, verified_input, verify

TARGETS = ("H-1922", "H-248", "H-962", "H-313", "H-959", "H-311", "H-319")
FONTS = ("NotoSansLinearB-Regular.ttf", "NotoSansCuneiform-Regular.ttf")


def fetch(folder):
    folder.mkdir(exist_ok=True, parents=True)
    with (OUT/"sources.csv").open(encoding="utf-8") as src:
        for r in csv.DictReader(src):
            p = folder/r["file"]
            if not p.exists():
                with urllib.request.urlopen(r["url"], timeout=120) as f:
                    data = f.read()
                if hashlib.sha256(data).hexdigest() != r["sha256"]:
                    raise ValueError("Source hash mismatch for "+p.name)
                p.write_bytes(data)
            verified_input(p)


def reference():
    linear = {}
    for cp in range(0x10000, 0x10100):
        name = ud.name(chr(cp), "")
        if not name.startswith("LINEAR B "):
            continue
        label = name[9:].lower()
        if label.startswith("syllable"):
            label = "syllable "+label.split()[-1]
        elif label.startswith("ideogram"):
            label = " ".join(w for w in label.split()[1:] if not (w.startswith("b") and w[1:2].isdigit()))
            label = label or "unnamed ideogram"
        linear[chr(cp)] = (name, label, 0)
    for i in range(45):
        digit = (i % 9 + 1)*10**(i//9)
        c = chr(0x10107+i)
        linear[c] = (ud.name(c), str(digit), digit)
    sumerian = {}
    with (OUT/"readings.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            c = r["glyph"]
            prev = sumerian.get(c, ("", "", 0))[1]
            label = r["value"]+" ["+r["gloss"]+"]"
            sumerian[c] = (r["sign"], prev+" / "+label if prev else label, 0)
    for group, points in (("diš", [0x12079, 0x1222b, *range(0x12408, 0x1240f)]),
                          ("aš", [0x12038, *range(0x12400, 0x12408)])):
        for n, cp in enumerate(points, 1):
            c = chr(cp)
            assert c not in sumerian
            sumerian[c] = (ud.name(c), f"{n}({group})", n)
    return {"Linear B": linear, "Sumerian": sumerian}


def feature(ink):
    y, x = np.nonzero(ink >= 128)
    if not len(x):
        raise ValueError("No ink")
    box = ink[y.min():y.max()+1, x.min():x.max()+1]
    h, w = box.shape
    scale = 56/max(w, h)
    w, h = max(1, round(w*scale)), max(1, round(h*scale))
    a = np.zeros((64, 64))
    i, j = (64-h)//2, (64-w)//2
    a[i:i+h, j:j+w] = np.asarray(Image.fromarray(box).resize((w, h), Image.Resampling.LANCZOS))
    a = gaussian_filter(a, 1.6).ravel()
    return a/np.linalg.norm(a)


def donors(font_path, chars):
    verified_input(font_path)
    font = ImageFont.truetype(str(font_path), size=192, layout_engine=ImageFont.Layout.BASIC)
    features = []
    for c in chars:
        glyph = font.getmask(c, mode="L")
        if bytes(glyph) == bytes(font.getmask(chr(0x10ffff), mode="L")):
            raise ValueError("Missing glyph "+hex(ord(c)))
        features.append(feature(np.array(glyph, dtype=np.uint8).reshape(glyph.size[::-1])))
    return np.array(features)


def images(folder, codes):
    path = folder/"indus.zip"
    verified_input(path)
    with zipfile.ZipFile(path) as z:
        index = {Path(p).name: p for p in z.namelist() if "/icit/full/" in p}
        for code in codes:
            with Image.open(io.BytesIO(z.read(index["S"+code+".jpg"]))) as img:
                yield feature(255-np.asarray(img.convert("L")))


def compare(folder, counts, refs):
    codes = sorted(counts)
    x = np.array(list(images(folder, codes)))
    results, choices = [], {}
    for (script, vocab), fname in zip(refs.items(), FONTS, strict=True):
        chars = sorted(vocab)
        y = donors(folder/fname, chars)
        scores = x @ y.T
        for i, code in enumerate(codes):
            order = np.argsort(-scores[i], kind="stable")
            choices[code, script] = chars[order[0]]
            for rank, j in enumerate(order[:2], 1):
                c = chars[j]
                name, gloss, numeral = vocab[c]
                results.append([code, counts[code], script, rank, c, f"U+{ord(c):05X}", name, gloss,
                                numeral or "", f"{scores[i,j]:.5f}", f"{scores[i,order[0]]-scores[i,order[1]]:.5f}"])
    return results, choices


def controls(counts, refs, choices):
    targets = [s for s in sorted(counts) if 31 <= int(s) <= 39]
    actual = [int(s)-30 for s in targets]
    for script, vocab in refs.items():
        guess = [vocab[choices[s, script]][2] for s in targets]
        def score(nums):
            return sum(i == j for i, j in zip(nums, guess))
        hits = score(actual)
        null = Counter(score(order) for order in permutations(actual))
        yield [script, len(vocab), " ".join(targets), " ".join(str(v or "-") for v in guess), hits,
               sum(null.values()), sum(n for x, n in null.items() if x >= hits)]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", type=Path)
    p.add_argument("folder", type=Path)
    p.add_argument("--fetch", action="store_true")
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    if args.fetch:
        fetch(args.folder)
    lines = load(args.csv)
    counts = Counter(s for t, *_ in lines for s in t)
    assert len(counts) == 637
    refs = reference()
    rows, picks = compare(args.folder, counts, refs)
    verify("matches", "indus frequency reference rank glyph unicode name donor_reading number cosine gap", rows, args.write)
    verify("counts", "reference pool codes numerical_guesses hits permutations at_least_hits",
           controls(counts, refs, picks), args.write)
    probes = []
    for name in TARGETS:
        for t, label, *_ in lines:
            if label != name:
                continue
            for script, vocab in refs.items():
                symbols = [picks[c, script] for c in t]
                probes.append([name, " ".join(t), script, " ".join(symbols),
                               " · ".join(vocab[c][1] for c in symbols)])
    assert len(probes) == 4*len(TARGETS)
    verify("substitutions", "tablet field reference glyphs mechanical_substitution", probes, args.write)


if __name__ == "__main__":
    main()
