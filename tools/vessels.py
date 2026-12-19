"""Study 107. Compare vessel profiles, stroke counts and printed scales."""
import argparse
import csv
import hashlib
import io
import math
import re
import subprocess
import tempfile
from collections import defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import mean, median

from boundaries import GOOD, read
from recount import STUDIES

ROOT = STUDIES / "107-vessels"
SCAN = "47a4da4227cfb7baa56d6a561e25797225499d0ec54f5a702a82c67ab4746d4d"
FORM = re.compile(r"\+(?:700-03[1-79]|03[1-79](?:-700)?)\+")
UNITS = (22.6, 40.3)


def rows(source):
    with (ROOT / (source + ".csv")).open(encoding="utf8") as file:
        return list(csv.DictReader(file))


def candidates(fields, cat):
    for key, faces in fields.items():
        obj = faces[0]
        if (obj["type"].startswith("POT") and obj["preservation"] == "complete"
                and obj["cisi"] not in ("-", "")
                and any(FORM.fullmatch(f["text"]) for f in faces)):
            alt = cat.get(key, {})
            yield [key, obj["cisi"], obj["site"], obj["condition"], alt.get("excavation", ""),
                   " ".join(f["text"] for f in faces), alt.get("text_code", "")]


def tablets(fields, clean):
    screened = {(key, "+"+"-".join(q)+"+") for q, key, *_ in clean}
    for key, faces in fields.items():
        obj = faces[0]
        if obj["site"] != "Harappa" or not obj["type"].startswith("TAB"):
            continue
        for i, face in enumerate(faces):
            code = face["text"]
            if "700" not in code or not FORM.fullmatch(code):
                continue
            n = int(re.search(r"03([1-79])", code)[1])
            rest = [r["text"] for j, r in enumerate(faces) if i != j] or [""]
            for other in rest:
                kept = (key, code) in screened and (key, other) in screened
                yield [key, obj["cisi"], obj["type"], obj["condition"], face["id"], code,
                       n, other, int(kept), int(kept and obj["condition"] in GOOD)]


def companions(pairs):
    for label, flag in [("screened", -2), ("Fair_or_better", -1)]:
        groups = defaultdict(lambda: defaultdict(set))
        for row in pairs:
            if row[flag]:
                groups[row[7]][row[6]].add(row[0])
        for code, counts in sorted(groups.items()):
            yield [label, code, " ".join(map(str, sorted(counts))), len(counts),
                   *[len(counts.get(n, ())) for n in (1, 2, 3, 4, 5, 6, 7, 9)]]


def paired_counts(pairs):
    for label, flag in [("screened", -2), ("Fair_or_better", -1)]:
        for mode in ("strokes", "with_adjacent_700"):
            groups = defaultdict(lambda: defaultdict(set))
            for row in pairs:
                if not row[flag]:
                    continue
                other = row[7][1:-1].split("-")
                for i, sign in enumerate(other):
                    if not re.fullmatch("03[1-79]", sign):
                        continue
                    left, right = other[:i], other[i+1:]
                    if mode == "with_adjacent_700":
                        if left[-1:] == ["700"]:
                            left = left[:-1]
                        if right[:1] == ["700"]:
                            right = right[1:]
                    frame = " ".join(left + ["?"] + right)
                    groups[frame][int(sign[-1]), row[6]].add(row[0])
            for frame, counts in sorted(groups.items()):
                for (a, b), keys in sorted(counts.items()):
                    yield [label, mode, frame, len(counts), a, b, " ".join(map(str, sorted(keys)))]


def volume(profile):
    """Litres in a solid of revolution with piecewise linear radii (cm)."""
    return math.pi * sum((h-z) * (a*a + a*b + b*b) for (z, a), (h, b)
                         in zip(profile, profile[1:])) / 3000


def inset(points, wall):
    floor = points[-1][0] - wall
    kept = [(z, max(0, r-wall)) for z, r in points if z < floor]
    i = len(kept)
    za, a = points[i-1]
    zb, b = points[i]
    return kept + [(floor, max(0, a+(b-a)*(floor-za)/(zb-za)-wall))]


def sections():
    pots = defaultdict(list)
    for row in rows("profiles"):
        pots[row["object"]].append(row)
    h = [(int(r["y"])*.08, (int(r["axis"])-int(r["inner_left"]))*0.08)
         for r in pots["H95-2661"] if r["inner_left"]]
    target = volume(h)
    for factor in (.90, 1, 1.10):
        scale = factor * 30 / 284
        k = [(int(r["y"])*scale, (int(r["right"])-int(r["left"]))*scale/2)
             for r in pots["K-90"]]
        for wall in (0.5, 1, 1.5, 2):
            estimate = volume(inset(k, wall))
            yield [factor, wall, round(estimate, 3), round(target, 3), round(target/estimate, 3)]


def compare():
    data = rows("estimates")
    for name in ("profile_L", "sphere_L", "ellipsoid_L"):
        for reading in (6, 7):
            ratios = [float(d[name])/n for d, n in zip(data[:3], (3, reading, 7), strict=True)]
            assert [r["object"] for r in data[:3]] == ["H-372", "H-371", "H-370"]
            for i, (d, n) in enumerate(zip(data[:3], (3, reading, 7), strict=True)):
                litres = float(d[name])
                pred = n*mean(x for j, x in enumerate(ratios) if i != j)
                yield [name, reading, d["object"], n, litres, round(ratios[i], 3),
                       round(pred, 3), round(100*(pred/litres-1), 2)]


def fixed():
    for d in rows("estimates"):
        for key in ("nominal_count", "other_count"):
            if not d[key]:
                continue
            n = int(d[key])
            litres = float(d["profile_L"])
            for unit in UNITS:
                yield [d["object"], n, litres, round(litres/n, 3), unit, round(n*unit, 2),
                       round(100*(n*unit/litres-1), 2)]


def positions():
    cuts = defaultdict(list)
    for r in rows("cuts"):
        cuts[r["object"]].append(tuple(int(r[x]) for x in ("x_top", "y_top", "x_bottom", "y_bottom")))
    for label, n in [("H-370", 7), ("H-371", 6), ("H-372", 3)]:
        marks = cuts[label]
        # Match the first n tall strokes at y halfway down the first stroke.
        y = (marks[0][1]+marks[0][3])/2
        xs = [x+(b-x)*(y-a)/(c-a) for x, a, b, c in marks]
        pitch = median(xs[i]-xs[i-1] for i in range(1, n))
        near = math.dist(marks[-1][2:], marks[-2][2:]) if label == "H-371" else (
            math.dist(marks[-1][:2], marks[-2][:2]) if label == "H-372" else None)
        yield [label, n, round(pitch, 2), round((xs[n]-xs[n-1])/pitch, 2) if n < len(xs) else "",
               round(near, 2) if near is not None else "", round(near/pitch, 2) if near is not None else ""]


def calibration():
    extents = {r["label"]: float(Fraction(r["first_in"]))*25.4
               for r in rows("../099-size/vats")}
    for r in rows("scales"):
        name = r["object"]
        for side in "AB":
            pixels = int(r[side+"_right_px"]) - int(r[side+"_left_px"])
            raw = pixels * 25.4 / 100 / 2
            yield [name, side, pixels, round(raw, 3), round(extents[name], 4), round(extents[name]/raw, 3)]


def bounds(extents):
    for r in extents:
        # 50% reproduction at 100 pixels per inch. Use the full exterior cylinder.
        d, h = [float(r[x])*2*2.54/100 for x in ("width_px", "height_px")]
        cylinder = math.pi*d*d*h/4000
        for n in (2, 3):
            for unit in UNITS:
                yield [r["threshold"], round(d, 3), round(h, 3), round(cylinder, 3),
                       round(8*cylinder, 3), n, unit, round(unit*n, 1), round((unit*n/cylinder)**(1/3), 3)]


def inspect_scan(pdf):
    from PIL import Image
    if hashlib.sha256(pdf.read_bytes()).hexdigest() != SCAN:
        raise ValueError("Expected the IGNCA scan listed in the methods")
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "image"
        subprocess.run(["pdfimages", "-f", "271", "-l", "271", "-j", pdf, path], check=True)
        with Image.open(str(path)+"-000.jpg") as im:
            gray = im.convert("L")
    assert gray.size == (807, 1150)
    extents, contrasts = [], []
    for t in (190, 202, 215, 226):
        mask = gray.crop((51, 48, 292, 423)).point(lambda p: 255 if p < t else 0)
        x, y, x1, y1 = mask.getbbox()
        extents.append([t, x+51, y+48, x1-x, y1-y])
    # Check all nearby parallel tracks. Reference x is defined at row 200.
    for x in range(515, 562):
        values = []
        for y in range(205, 257):
            i = x + round(.17*(y-200))
            values.append(sum(gray.getpixel((i+j+3, y))-gray.getpixel((i+j, y))
                              for j in (-1, 0, 1))/3)
        contrasts.append([x, round(mean(values), 2), sum(v > 15 for v in values), len(values)])
    return extents, contrasts


def main():
    p = argparse.ArgumentParser()
    p.add_argument("data", type=Path)
    p.add_argument("--scan", type=Path, help="Recheck the H-373 measurements in CISI I")
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    fields, cat, clean = read(args.data)

    def table(name, head, values):
        dest = ROOT / (name + ".csv")
        f = io.StringIO()
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(head.split())
        writer.writerows(values)
        if args.write:
            dest.write_text(f.getvalue(), encoding="utf8")
        elif dest.read_text(encoding="utf8") != f.getvalue():
            raise ValueError("Mismatch in " + name)

    if args.scan:
        boxes, tracks = inspect_scan(args.scan)
        table("extents", "threshold left_px top_px width_px height_px", boxes)
        table("contrast", "x_at_200 mean_delta rows_over_15 rows", tracks)
        print("Plate dimensions and parallel tracks verified.")
    table("search", "key object site grade field face_codes other_first", candidates(fields, cat))
    pairs = list(tablets(fields, clean))
    table("tablets", "key object type grade field code n companion screened Fair_or_better", pairs)
    table("companions", "filter companion counts distinct n1 n2 n3 n4 n5 n6 n7 n9", companions(pairs))
    table("paired", "filter mode frame distinct_pairs inside opposite keys", paired_counts(pairs))
    table("calibration", "object face pixels scan_mm field_mm factor", calibration())
    table("bounds", "threshold diameter_cm height_cm cylinder_L doubled_linear_L cuts unit_L predicted_L min_factor",
          bounds(rows("extents")))
    table("pitch", "object run_length median_pitch_px next_pitch_ratio near_gap_px near_gap_ratio", positions())
    table("predictions", "model H371_reading held_out cuts estimated_L per_cut_L predicted_L error_pct", compare())
    table("units", "object strokes profile_L per_stroke_L unit_L predicted_L error_pct", fixed())
    table("rims", "K_scale_factor K_wall_cm K90_L H2263_L ratio", sections())
    print("Vessel candidates, scale, bounds, readings, capacity checks and profiles verified.")


if __name__ == "__main__":
    main()
