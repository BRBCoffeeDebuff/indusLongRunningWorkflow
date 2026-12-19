"""Study 110. Compare paired grids and check a room list against the excavation report."""
import argparse
import csv
import io
import re
from collections import Counter
from itertools import combinations
from pathlib import Path

from boundaries import GOOD, read
from recount import STUDIES

ROOT = STUDIES / "110-panels"
START = {"H-49", "M-401", "H-72", "M-382"}
PREDICT = {"M-371", "M-400", "M-1315"}
DIMENSIONS = ("left_columns", "left_rows", "right_columns", "right_rows")


def inputs(name):
    with (ROOT / (name + ".csv")).open(encoding="utf8") as src:
        return list(csv.DictReader(src))


def dimensions(row):
    if row["confidence"] == "partial":
        return None
    cols, rows, c, r = (int(row[key]) for key in DIMENSIONS)
    return cols * rows, c * r


def space(row, width, delta=0):
    """Allow the boundaries to move by up to |delta| pixels in opposite directions."""
    x0, x1, x2, x3, y1, y2 = (int(row[key]) for key in "x0 x1 x2 x3 y1 y2".split())
    if not (x0 < x1 < x2 < x3 and y1 < y2 and width > 0):
        raise ValueError(row)
    unit = width / (x3 - x0 - 2 * delta)
    return (x2 - x1 + 2 * delta) * (y2 - y1 + 2 * delta) * unit ** 2 / 2


def select(fields, cat, clean, plates):
    """Two volumes. Include the three named predictions and all additional staff cases."""
    by_name = {row["object"]: row for row in plates}
    seen = set()
    for q, key, site, medium, grade in clean:
        name = fields[key][0]["cisi"]
        if medium != "SEAL" or "617" not in q or fields[key][0]["type"] not in ("SEAL:S", "SEAL:R"):
            continue
        if not re.fullmatch(r"[HM]-[0-9]+", name):
            continue
        if int(name[2:]) > (1658 if name.startswith("M") else 1011):
            continue
        meta = cat[key]
        width = meta["horizontal_mm"]
        staff = q[:2] == ("617", "142")
        if not width and not staff:
            continue
        row = by_name[name]
        counts = dimensions(row)
        group = ("initial" if name in START else "prediction" if name in PREDICT else
                 "additional staff" if staff else "comparison")
        if name in PREDICT and not (staff and len(q) > 2):
            raise ValueError(name)
        seen.add(name)
        values = {}
        if width and counts:
            values = dict(width=width, slot=width / len(q), split=width / (len(q) + 1),
                          area=space(row, width), low=space(row, width, -4), high=space(row, width, 4))
        yield dict(object=name, key=key, field=meta["excavation"], shape={"SEAL:S": "square", "SEAL:R": "rectangular"}[fields[key][0]["type"]],
                   grade=grade,
                   text=" ".join(q), group=group, confidence=row["confidence"], width_mm=width or "",
                   left=counts[0] if counts else "", right=counts[1] if counts else "",
                   cells=sum(counts) / 2 if counts else "", **values)
    if seen != set(by_name) or len(plates) != len(seen):
        raise ValueError("Check plate coverage")


def pairs(rows, feature, within=False, bounded=False):
    """Count directional comparisons once per pair of objects. Discard no ties silently."""
    stat = Counter()
    for a, b in combinations(rows, 2):
        if within and a["shape"] != b["shape"]:
            continue
        small, large = sorted([a, b], key=lambda r: r[feature])
        if small["cells"] == large["cells"]:
            stat["same cells"] += 1
        elif small[feature] == large[feature] or (bounded and small["high"] >= large["low"]):
            stat["space tie"] += 1
        else:
            stat["up" if small["cells"] < large["cells"] else "down"] += 1
    return [stat[key] for key in ("up", "down", "same cells", "space tie")]


def scores(records):
    known = [r for r in records if "area" in r]
    for group, rows in [
        ("all", known),
        ("without starting four", [r for r in known if r["object"] not in START]),
        ("clear and graded", [r for r in known if r["confidence"] == "clear" and r["grade"] in GOOD]),
        ("square", [r for r in known if r["shape"] == "square"]),
        ("rectangular", [r for r in known if r["shape"] == "rectangular"]),
        ("M-252 both eight", [dict(r, cells=8) if r["object"] == "M-252" else r for r in known]),
        ("M-252 both ten", [dict(r, cells=10) if r["object"] == "M-252" else r for r in known]),
    ]:
        for within in ([False] if group in ("square", "rectangular") else [False, True]):
            for feature in ["width", "slot", "split", "area", "area interval"]:
                bounded = feature == "area interval"
                yield [group, len(rows), int(within), feature,
                       *pairs(rows, "area" if bounded else feature, within, bounded)]


def copies(records):
    """Predict the right panel from the left, compared to right counts on other seals."""
    for scope, rows in [
        ("measured", [r for r in records if "area" in r]),
        ("clear and graded", [r for r in records if "area" in r and
                              r["confidence"] == "clear" and r["grade"] in GOOD]),
        ("without starting four", [r for r in records if "area" in r and r["object"] not in START]),
    ]:
        for row in rows:
            others = Counter(r["right"] for r in rows if r["object"] != row["object"])
            modes = sorted(k for k, n in others.items() if n == max(others.values()))
            yield [scope, row["object"], row["left"], row["right"], int(row["left"] == row["right"]),
                   others[row["left"]], sum(others.values()),
                   " ".join(map(str, modes)), round(int(row["right"] in modes) / len(modes), 6)]


def bars(q):
    """Complete fields only, either order. Short ticks and long fields stay separate."""
    if len(q) == 2 and "700" in q:
        other = q[1 - q.index("700")]
        if re.fullmatch("03[1-9]", other):
            return int(other[-1])
    return None


def contexts(fields, cat, clean, finds):
    for r in finds:
        k, = [k for k, m in cat.items() if m["site"] == "Harappa" and m["excavation"] == r["field"]]
        if cat[k]["house"] != r["square"]:
            raise ValueError(r["field"])
        seq = [u["text"] for u in fields.get(k, ())]
        n = [bars(q) for q, key, *_ in clean if key == k and bars(q)]
        yield [r["group"], r["field"], k, fields[k][0]["cisi"] if seq else "", r["page"],
               r["item"], r["square"], r["depth_in"], cat[k]["phase"], r["description"],
               " | ".join(seq), n[0] if len(n) == 1 else "", r["plate"], r["observations"]]


def related(fields, cat, clean):
    """Follow the same four-code field to other media and index the copper parallels."""
    for q, k, site, medium, grade in clean:
        if medium != "TAB":
            continue
        if q == ("400", "740", "892", "617"):
            group = "Harappa"
        elif q == ("400", "740", "898", "617"):
            group = "reversed third sign"
        elif q[:2] == ("617", "142") and fields[k][0]["type"] == "TAB:C":
            group = "copper"
        else:
            continue
        meta = cat[k]
        other = [r["text"] for r in fields[k] if r["text"] != "+" + "-".join(q) + "+"]
        yield [group, k, fields[k][0]["cisi"], meta["excavation"], site, fields[k][0]["type"],
               grade, meta["material"], meta["shape"], " ".join(q), " | ".join(other)]


def comparisons(fields, cat, clean, finds):
    groups = {r["field"]: r["group"] for r in finds}
    for q, k, site, _, grade in clean:
        if site != "Harappa" or fields[k][0]["type"] != "TAB:B" or not bars(q):
            continue
        meta = cat[k]
        number, shape = meta["excavation"], meta["shape"]
        group = groups.get(number, "elsewhere")
        guess = 2 if shape in ("prism", "circular") else 3 if shape else ""
        other = " | ".join(r["text"] for r in fields[k] if r["text"] != "+" + "-".join(q) + "+")
        yield [k, fields[k][0]["cisi"], number, group, meta["area"], meta["phase"], shape, grade,
               " ".join(q), other, bars(q), guess]


def shape_scores(rows):
    eligible = [r for r in rows if r[-2] in (2, 3) and r[-1] != ""]
    discovery = [r for r in eligible if r[3] in ("room", "scattered")]
    seen = {r[9] for r in discovery}
    for scope, sample in [
        ("discovery", discovery),
        ("remaining", [r for r in eligible if r not in discovery]),
        ("different other face", [r for r in eligible if r[9] and r[9] not in seen]),
        ("known area outside J", [r for r in eligible if r[4] and r[4] != "D" and not r[2].startswith("J")]),
    ]:
        for collapse in (False, True):
            cases = [(r[-2], r[-1], r[6], r[9], r[0] if not r[9] else None) for r in sample]
            if collapse:
                cases = list(set(cases))
            counts = Counter(x[:2] for x in cases)
            yield [scope, int(collapse), len(cases), counts[2, 2], counts[2, 3], counts[3, 2],
                   counts[3, 3], counts[2, 2] + counts[3, 3], counts[3, 2] + counts[3, 3]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    fields, cat, clean = read(args.folder)

    def table(name, header, rows):
        stream = io.StringIO()
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)
        dest = ROOT / (name + ".csv")
        if args.write:
            dest.write_text(stream.getvalue(), encoding="utf8")
        elif dest.read_text(encoding="utf8") != stream.getvalue():
            raise ValueError("Mismatch in " + name)

    records = list(select(fields, cat, clean, inputs("plates")))
    header = "object key field shape grade text group confidence width_mm left right cells slot split area low high"
    table("seals", header, ([round(r[h], 4) if isinstance(r.get(h), float) else r.get(h, "")
                             for h in header.split()] for r in records))
    table("space", "scope n within_shape predictor more fewer same_cells tied_or_overlapping_space", scores(records))
    table("copies", "scope object left right match cross_matches other_seals other_modes modal_credit", copies(records))
    finds = inputs("finds")
    table("rooms", "group field key object source item square depth_inches stratum form raw strokes plate note",
          contexts(fields, cat, clean, finds))
    rows = list(comparisons(fields, cat, clean, finds))
    table("shapes", "key object field group area phase form grade pair other strokes guess", rows)
    table("checks", "scope collapse n two_guess2 two_guess3 three_guess2 three_guess3 correct always_three",
          shape_scores(rows))
    table("related", "group key object field site type grade material shape text other",
          related(fields, cat, clean))
    print("Checked seven tables for Study 110.")


if __name__ == "__main__":
    main()
