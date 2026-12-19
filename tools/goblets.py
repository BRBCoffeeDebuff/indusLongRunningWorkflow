"""Study 119. Compare stamps, tablet readings and estimates from pottery sections."""
import argparse
import csv
import io
from collections import Counter, defaultdict
from itertools import product
from math import dist, pi
from pathlib import Path

from boundaries import GOOD, STUDIES, read

OUT = STUDIES / "119-goblets"
PEAKS = ("460", "463")
BOX, TRIANGLE = "510", "503"
POSITIONS = ((-1, "before"), (1, "after"))
DRAWING = "10.46"
PHOTO_MM = dist((62, 385), (831, 300)) * 6 * 25.4 / (832 - 144)


def rows(name):
    with (OUT / (name + ".csv")).open() as f:
        return list(csv.DictReader(f))


def profiles():
    base = {r["figure"]: int(r["foot_y_px"]) for r in rows("calibration") if r["foot_y_px"]}
    knots = defaultdict(list)
    for r in rows("profiles"):
        knots[r["figure"]].append((int(r["y_px"]), int(r["axis_px"]) - int(r["inside_left_px"])))
    for fig, points in knots.items():
        top = points[0][0]
        assert all(a[0] < b[0] for a, b in zip(points, points[1:]))
        assert points[-1][1] == 0 and points[-1][0] < base[fig]
        yield fig, base[fig] - top, [(y - top, r) for y, r in points]


def volume(points, mm, wall_shift=0, gap=0):
    """mL below a horizontal plane gap mm down from lip. Positive shift expands cavity."""
    knots = [(z * mm, max(0, r + wall_shift) * mm if r else 0) for z, r in points]
    ml = 0.0
    for (z, a), (end, b) in zip(knots, knots[1:]):
        if end <= gap:
            continue
        if z < gap:
            a += (b - a) * (gap - z) / (end - z)
            z = gap
        ml += pi * (end - z) * (a * a + a * b + b * b) / 3000
    return ml


def estimates():
    sections = list(profiles())
    mm = PHOTO_MM / next(h for fig, h, _ in sections if fig == DRAWING)
    for fig, h, pts in sections:
        levels = {"lip": 0, "5mm": 5, "10mm": 10}
        if fig == DRAWING:
            levels.update({"stamp-top": (136 - 67) * mm, "stamp-base": (174 - 67) * mm})
        for factor, shift, name in product((1, .95, 1.05), (0, -5, 5), levels):
            step = mm * factor
            gap = levels[name] * (factor if name.startswith("stamp") else 1)
            ml = volume(pts, step, shift, gap)
            yield (fig, factor, shift, name, round(h * step, 2), round(gap, 2),
                   round(ml, 2), round(ml / 3, 2) if fig == DRAWING else "")


def neighbours(lines, direction):
    """Values count distinct lines. A repeated pair in a line is counted once."""
    table = defaultdict(Counter)
    for seq in lines:
        for a, b in set(zip(seq, seq[1:])):
            key, other = (a, b) if direction == -1 else (b, a)
            table[key][other] += 1
    return table


def followers(clean):
    """Select the candidates using the box alone. Keep the original design keys."""
    for grade in ("any", "Fair+"):
        lines = {q for q, _, s, a, b in clean if a == "SEAL" and s != "Harappa"
                 and (grade == "any" or b in GOOD)}
        before = neighbours(lines, -1)
        peaks = sorted(x for x, freq in before.items() if freq[BOX])
        for name, signs in (("before box", peaks), ("cups", ("697", "698", "700")),
                            ("threes", ("003", "033")), ("upper stem", ("590",))):
            seen = Counter()
            for q in lines:
                seen.update({b for a, b in zip(q, q[1:]) if a in signs})
            for x in set(seen) | {BOX, TRIANGLE, "722", "590"}:
                yield grade, name, " ".join(signs), x, seen[x]


def seals(clean):
    for grade in ("any", "Fair+"):
        pool = {q for q, _, s, a, b in clean if a == "SEAL" and s != "Harappa"
                and (grade == "any" or b in GOOD)}
        for join in (False, True):
            lines = {tuple("460" if join and x == "463" else x for x in q) for q in pool}
            edge = {p: neighbours(lines, p) for p, _ in POSITIONS}
            for box, wedge in product(("510", "590"), ("503", "722")):
                for (d, col), (e, row) in product(POSITIONS, repeat=2):
                    left, right = edge[d], edge[e]
                    eligible = left.keys() & right.keys()
                    hits = sorted(x for x in eligible if left[x][box] and right[x][wedge])
                    def support(tab, sign):
                        return sum(freq[sign] for freq in tab.values())
                    yield (grade, "merged" if join else "separate", len(lines), box, col,
                           wedge, row, len(eligible), support(left, box), support(right, wedge),
                           len(hits), " | ".join(f"{x} {left[x][box]}+{right[x][wedge]}" for x in hits))


def objects(fields, cat):
    for k in sorted(fields):
        rr = fields[k]
        if k not in {3963, 1211, 427} and not any("697" in v["text"] for v in rr):
            continue
        v = rr[0]
        c = cat.get(k, {})
        yield (k, v["cisi"], v["type"], v["condition"], c.get("excavation", ""),
               c.get("id_no", ""), c.get("m77id", ""), " | ".join(r["text"] for r in rr))


def witnesses(fields, clean):
    accepted = {(q, k) for q, k, *_ in clean}
    for k, rr in sorted(fields.items()):
        for v in rr:
            q = tuple(v["text"].strip("+").split("-"))
            if BOX not in v["text"] and not (v["type"].startswith("SEAL") and TRIANGLE in v["text"]):
                continue
            yield (k, v["cisi"], v["site"], v["type"], v["condition"], v["text"],
                   (q, k) in accepted, v["site"] != "Harappa" and v["type"].startswith("SEAL")
                   and (q, k) in accepted)


def fields_check(clean):
    for grade in ("any", "Fair+"):
        for area in ("tablets", "all"):
            seqs = {q for q, k, s, a, b in clean if (area == "all" or a == "TAB")
                    and (grade == "any" or b in GOOD)}
            for focus in (BOX, TRIANGLE):
                sub = [q for q in seqs if focus in q]
                with_peak = [q for q in sub if any((x, focus) in zip(q, q[1:]) for x in PEAKS)]
                yield grade, area, focus, len(sub), len(with_peak)


def matching(q, pat):
    """Each match leaves a possibly empty left and right context."""
    for i in range(len(q) - len(pat) + 1):
        if q[i:i + len(pat)] == pat:
            yield q[:i], q[i + len(pat):]


def expansion(clean):
    grouped = defaultdict(list)
    for q, k, _, a, _ in clean:
        if a == "TAB":
            grouped[k].append(q)
    tablets = {q for rr in grouped.values() for q in rr}
    for area in ("tablets", "all"):
        seqs = {q for q, _, _, a, _ in clean if area == "all" or a == "TAB"}
        for target in ("697", "698"):
            inside = {pair for q in tablets if len(q) > 1 for pair in matching(q, (target,))}
            other = {v for rr in grouped.values() if (target,) in rr for v in rr if v != (target,)}
            for kind, num, order in product((0, 30), range(1, 10), ("first", "last")):
                count = f"{kind + num:03d}"
                pat = ("700", count) if order == "first" else (count, "700")
                contexts = {pair for q in seqs for pair in matching(q, pat)}
                companions = {v for rr in grouped.values() if pat in rr for v in rr if v != pat}
                lefts = {l[-1] for l, _ in inside if l}
                rights = {r[0] for _, r in inside if r}
                left = {l + pat + r for l, r in contexts if l and l[-1] in lefts}
                right = {l + pat + r for l, r in contexts if r and r[0] in rights}
                yield (target, area, " ".join(pat), len({l + pat + r for l, r in contexts}),
                       sum(bool(l) for l, r in contexts), sum(bool(r) for l, r in contexts),
                       len(left), len(right), len(inside & contexts), len(other), len(companions),
                       len(other & companions), " | ".join(" ".join(q) for q in sorted(left | right)))


def contexts(clean, fields):
    for q, k, s, a, b in clean:
        if ("151" in q[1:] or "697" in q or "698" in q or
                (len(q) > 2 and any(z in {("033", "700"), ("700", "033"),
                                                 ("003", "700"), ("700", "003")}
                                    for z in zip(q, q[1:])))):
            yield k, fields[k][0]["cisi"], a, b, " ".join(q)


def tables(fields, cat, clean):
    yield "objects", "key object type grade field_no id_no M77 line_fields", objects(fields, cat)
    yield "capacity", "figure scale radius_change_px level height_mm headspace_mm ml third_ml", estimates()
    yield "seals", ("grade peaks designs box position_to_box wedge position_to_wedge eligible_signs "
                    "box_pairs wedge_pairs matches codes_and_support"), seals(clean)
    yield "witnesses", "key object site type grade text clean in_seal_test", witnesses(fields, clean)
    yield "followers", "grade group predictors follower designs", followers(clean)
    yield "transfer", "grade pool neighbour designs after_peak", fields_check(clean)
    yield "expansion", ("target pool proposed designs has_left has_right same_left same_right exact_frame "
                        "target_companions proposed_companions exact_companion shared_neighbour_lines"), expansion(clean)
    yield "contexts", "key object medium grade design", contexts(clean, fields)


def run(folder, write=False):
    for name, header, records in tables(*read(folder)):
        buf = io.StringIO()
        writer = csv.writer(buf, lineterminator="\n")
        writer.writerow(header.split())
        data = sorted(records)
        writer.writerows(data)
        f = OUT / (name + ".csv")
        if write:
            f.write_bytes(buf.getvalue().encode())
        if f.read_bytes() != buf.getvalue().encode():
            raise ValueError(f"Mismatch in {f}")
        print(name, len(data))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    run(args.folder, args.write)
