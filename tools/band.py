"""Study 124. H-1800, the two ends of its stroke group and the Trench V finds."""
import argparse
import csv
import io
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

from boundaries import GOOD, STUDIES, read

OUT = STUDIES / "124-band"
PAIR = ("700", "033")
FORK = ("740", "390")
TARGET = 376


def manual(name):
    with (OUT / (name + ".csv")).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def positions(clean):
    # Prefix matches with a further position, and an entire SEPARATE stroke field.
    # No assumptions about how two fields are ordered within a key.
    index = defaultdict(set)
    for q, k, site, medium, grade in clean:
        if medium == "TAB" and k != TARGET:
            index[k].add(q)
    for comb in (True, False):
        prefix = (("400",) if comb else ()) + FORK
        for reverse in (False, True):
            want = PAIR[::-1] if reverse else PAIR
            for k, lines in index.items():
                if want in lines:
                    for q in lines:
                        if q[:len(prefix)] == prefix and len(q) > len(prefix):
                            yield k, q, want


def next_signs(clean):
    for name, keep in [
        ("all", lambda site, medium, grade: True),
        ("tablets", lambda site, medium, grade: medium == "TAB"),
        ("outside_Harappa", lambda site, medium, grade: site != "Harappa"),
        ("outside_Harappa_fair_plus", lambda site, medium, grade: site != "Harappa" and grade in GOOD)
    ]:
        # Filter before collapsing exact line duplicates.
        pool = {q for q, k, *meta in clean if k != TARGET and keep(*meta)}
        for with_rim in (True, False):
            counts = Counter()
            for q in pool:
                for i, sign in enumerate(q):
                    if sign == "390" and (i > 0 and q[i-1] == "740") == with_rim:
                        counts[q[i+1] if i+1 < len(q) else "END"] += 1
            n = counts.total() - counts["END"]
            yield [name, "740" if with_rim else "other_or_start", counts["590"],
                   n - counts["590"], counts["END"], n, counts.total()]


def boxes(clean):
    # Hold medium fixed while comparing the two possible box forms.
    lines = {q for q, k, site, medium, grade in clean if site != "Harappa" and medium == "SEAL"}
    for q in lines:
        for i, sign in enumerate(q):
            if sign not in ("510", "590"):
                continue
            if q[max(0, i-2):i] == FORK:
                context = "rim_fork"
            elif i and q[i-1] in ("460", "463"):
                context = "peaks_" + q[i-1]
            else:
                context = "other" if i else "start"
            yield [sign, context, i+1, " ".join(q)]


def following(text):
    # Keep damaged fields separate. Never cross a line or an uncertain separator.
    for m in re.finditer(r"(?<!\d)740-390(?=-\d{3}|[+\[/]|$)", text):
        tail = text[m.end():]
        code = re.match(r"-(\d{3})", tail)
        yield code[1] if code else ("END" if tail.startswith("+") else "open")


def gap(x0, x1, y0, y1, mark0, mark1):
    if not x0 <= mark0 < mark1 <= x1 or y0 >= y1:
        raise ValueError("Invalid view or mark bounds")
    longest = max(mark0-x0, x1-mark1)
    h = y1-y0
    # Stress each gap endpoint and each vertical limit by 5% of this height.
    return longest, h, longest/h, max(0, longest/h - .10)/1.10, (longest/h + .10)/.90


def layout(fields, clean):
    # Count eligible H numbers below 1000, including poor grades.
    keys = {}
    for q, k, site, medium, grade in clean:
        m = fields[k][0]
        code = re.fullmatch(r"H-(\d+)", m["cisi"])
        if (code and 1 <= int(code[1]) < 1000 and m["type"] == "TAB:B"
                and q in (PAIR, PAIR[::-1])):
            n = int(code[1])
            if n in keys:
                raise ValueError("Ambiguous field")
            keys[n] = k
    keys[1800] = TARGET
    points = manual("landmarks")
    if sorted(keys) != sorted(int(p["number"]) for p in points):
        raise ValueError("Missing or duplicated object")
    for p in points:
        n = int(p["number"])
        k = keys[n]
        cohort = "target" if n == 1800 else ("first" if 731 <= n <= 857 else "extra")
        row = [n, k, fields[k][0]["symbol"], p["quality"], cohort]
        if p["quality"] == "omit":
            yield row + [""] * 5
        else:
            width, height, *scores = gap(*(int(p[t]) for t in "x0 x1 y0 y1 mark0 mark1".split()))
            yield row + [width, height] + [f"{s:.3f}" for s in scores]


def bands():
    for r in manual("scale"):
        left, right, a, b, zero, end = (int(r[f]) for f in "x0 x1 left_band right_band ruler0 ruler30".split())
        if not (left < a < b < right and end > zero):
            raise ValueError("Check scale and stripe")
        mm = 30 / (end-zero)
        seen = (right-left)*mm
        inferred = (a+b-2*left)*mm
        yield [int(r["number"]), r["view"], f"{seen:.2f}", f"{inferred:.2f}", f"{inferred-seen:.2f}"]


def grid(major, sub):
    # Vats II pl. XI. North up. Subsquare numbers increase southward first.
    if major not in ("I", "J") or not 1 <= sub <= 25:
        raise ValueError("Outside I 12 and J 12")
    return 5 * (major == "J") + (sub-1)//5, (sub-1)%5


def distances():
    finds = {p["id"]: grid(p["major"], int(p["sub"])) for p in manual("finds")}
    x, y = finds["8892"]
    for name, (i, j) in finds.items():
        dx, dy = abs(i-x), abs(j-y)
        pairs = [(dx, dy), (max(0, dx-1), max(0, dy-1)), (dx+1, dy+1)]
        yield [name, i, j] + [f"{math.hypot(u, v)*20*.3048:.1f}" for u, v in pairs]


def tables(fields, cat, clean):
    yield "spacing", "number key motif quality cohort margin_px height_px ratio low high", layout(fields, clean)
    yield "length", "number view visible_mm if_centered_mm difference_mm", bands()
    yield "grid", "id col_from_west row_from_north centers_m nearest_m farthest_m", distances()
    yield "boxes", "sign preceding position line", boxes(clean)
    yield "followers", "pool before_390 square other end readable total", next_signs(clean)
    yield "matches", "key object main partner motif grade", (
        [k, fields[k][0]["cisi"], " ".join(q), " ".join(w), fields[k][0]["symbol"], fields[k][0]["condition"]]
        for k, q, w in positions(clean))
    rows = []
    intact = {(k, "+" + "-".join(q) + "+") for q, k, *_ in clean}
    for k, parts in fields.items():
        for part in parts:
            q = part["text"]
            for nxt in following(q):
                rows.append([part["id"], k, part["cisi"], part["site"], part["type"], part["condition"],
                             int((k, q) in intact), q, nxt])
    yield "instances", "field key object site type grade clean text after_pair", rows
    keys = {r[1] for r in rows} | {421, 467, 1665, 1666}
    yield "register", "key object excavation id_no type area grid material shape motif fields alternate", (
        [k, d["cisi"], cat.get(k, {}).get("excavation", ""), cat.get(k, {}).get("id_no", ""),
         d["type"], d["area-section"], d["room-grid"], d["material"], d["shape"], d["symbol"],
         " ".join(r["text"] for r in fields[k]), cat.get(k, {}).get("text_code", "")]
        for k in keys for d in [fields[k][0]])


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
