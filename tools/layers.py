"""Study 111. Compare Harappa tablets, excavation groups and repeated inscriptions."""
import argparse
import csv
import io
from collections import Counter, defaultdict
from itertools import combinations
from math import comb
from pathlib import Path

from boundaries import GOOD, read
from panels import bars, inputs
from recount import STUDIES

ROOT = STUDIES / "111-layers"
LEVELS = ("I", "II", "III", "IV", "V", "VI", "VII", "VIII")
TYPES = {"TAB:B": "relief", "TAB:I": "incised"}


def manual(name):
    with (ROOT / (name + ".csv")).open(encoding="utf8") as src:
        return list(csv.DictReader(src))


def index(fields, cat, clean):
    """Retain each catalogue key once. Match only one fully read companion face."""
    good = defaultdict(list)
    for q, k, site, medium, _ in clean:
        if site == "Harappa" and fields[k][0]["type"] in TYPES:
            good[k].append(q)
    for k, texts in good.items():
        marks = [q for q in texts if bars(q)]
        if not marks:
            continue
        n, = set(map(bars, marks))
        meta = cat.get(k, {})
        row = fields[k][0]
        other = [q for q in texts if not bars(q)]
        forms = {"+" + "-".join(q) + "+" for q in marks}
        rest = [r["text"] for r in fields[k] if r["text"] not in forms]
        if len(marks) != 1:
            status = "multiple count fields"
        elif "reconstru" in meta.get("notes", "").lower():
            status = "reconstructed"
        elif len(rest) != 1 or len(other) != 1:
            status = "other field incomplete or not unique"
        else:
            status = "paired"
        # The alternate export has H-1304 but the metadata export lacks key 5470.
        if not meta and (k != 5470 or row["area-section"] != "FTrench I"):
            raise ValueError(k)
        yield dict(key=k, object=row["cisi"], field=meta.get("excavation", row["excavation-idno"]),
                   medium=TYPES[row["type"]], material=meta.get("material", ""), form=meta.get("shape", row["shape"]),
                   area=meta.get("area", row["area-section"].removesuffix("Trench I")),
                   section=row["area-section"], square=meta.get("house", row["room-grid"].lstrip("-")),
                   level=meta.get("phase", row["phase"]).removeprefix("Stratum "), depth=row["depth"],
                   grade=row["condition"], preservation=row["preservation"],
                   width_mm=meta.get("horizontal_mm") or (row["horizontal(mm)"] if not meta else ""),
                   strokes=n, fields=len(marks), count=" ".join(marks[0]), other=" | ".join(rest), status=status,
                   companion=" ".join(other[0]) if status == "paired" else "")


def audit(records):
    source = manual("ledger")
    by_id = {int(r["key"]): r for r in source}
    if len(by_id) != len(source) or by_id.keys() - {r["key"] for r in records}:
        raise ValueError("Ledger coverage")
    for r in records:
        x = by_id.get(r["key"])
        if r["area"] == "F" and r["medium"] == "relief" and r["level"] in ("IV", "V") and not x:
            raise ValueError(r)
        if x and (r["area"] != "F" or x["field"] != r["field"]):
            raise ValueError(x)
        yield dict(r, page=x["page"] if x else "", zone=x["zone"] if x else "",
                   part=x["section"] if x else "", report_level=x["level"] if x else "",
                   report_form=x["form"] if x else "", report_material=x["material"] if x else "",
                   report_square=x["square"] if x else "",
                   inches=int(x["inches"]) if x and x["inches"] else "")


def counts(rows):
    c = Counter(r["strokes"] for r in rows)
    return [len(rows), c[1], c[2], c[3], c[4], c[6], round(c[2] / len(rows), 4) if rows else ""]


def unique(rows):
    """Keep one copy per (count, companion). No grouping of unreadable fields."""
    return list({(r["strokes"], r["companion"] or r["key"]): r for r in rows}.values())


def strata(records):
    for medium in TYPES.values():
        group = [r for r in records if r["area"] == "F" and r["medium"] == medium]
        for level in (*LEVELS, "other"):
            rows = [r for r in group if (r["level"] if r["level"] in LEVELS else "other") == level]
            yield ["catalogue", medium, "all", level, *counts(rows)]
        for level in ("IV", "V"):
            rows = [r for r in group if r["level"] == level]
            for label, subset in [
                ("distinct pairs", unique([r for r in rows if r["companion"]])),
                ("complete objects and graded", [r for r in rows if r["preservation"] == "complete"
                                                 and r["grade"] in GOOD]),
                ("rectangular", [r for r in rows if r["form"] == "rectangular"]),
                ("Trench I", [r for r in rows if r["section"] == "FTrench I"]),
            ]:
                yield ["catalogue", medium, label, level, *counts(subset)]
    # Only relief has full manual coverage of the starting IV and V lists.
    relief = [r for r in records if r["medium"] == "relief" and r["level"] in ("IV", "V") and r["area"] == "F"]
    for level in ("IV", "V"):
        rows = [r for r in relief if r["report_level"] == level]
        faience = [r for r in rows if r["report_material"] == "Faience"]
        for label, subset in [
            ("all", rows), ("distinct pairs", unique([r for r in rows if r["companion"]])),
            ("without tentative dump", [r for r in rows if r["part"] != "dump"]),
            ("faience", faience), ("faience rectangle", [r for r in faience if r["report_form"] == "rectangle"]),
            ("faience disc", [r for r in faience if r["report_form"] == "disc"]),
            ("Trench I south", [r for r in rows if r["zone"] == "Trench I" and r["part"] == "south"]),
            ("outside Trench I", [r for r in rows if r["zone"] != "Trench I"]),
        ] + [(z, [r for r in rows if r["zone"] == z]) for z in sorted({r["zone"] for r in relief})]:
            yield ["report", "relief", label, level, *counts(subset)]


def same(a, b, *keys):
    return int(all(a[key] and a[key] == b[key] for key in keys))


def matches(records):
    groups = defaultdict(list)
    for row in records:
        if row["companion"]:
            groups[row["companion"]].append(row)
    for text, rows in sorted(groups.items()):
        for a, b in combinations(sorted(rows, key=lambda r: (r["strokes"], r["key"])), 2):
            if a["strokes"] == b["strokes"]:
                continue
            form = same(a, b, "medium", "material", "form")
            broad = same(a, b, "medium", "report_material", "report_form", "report_level", "zone")
            local = int(broad and same(a, b, "part", "report_square"))
            gap = abs(a["inches"] - b["inches"]) if local and a["inches"] and b["inches"] else ""
            sizes = [a["width_mm"], b["width_mm"]]
            yield [text, a["key"], b["key"], a["object"], b["object"], a["strokes"], b["strokes"],
                   form, int(form and same(a, b, "area", "level")), broad, local, gap, *sizes]


def transfer(records):
    """Each companion gets one vote per screen, even when a mould recurs."""
    for scope in ("all", "graded", "graded form", "graded form without 8650"):
        groups = defaultdict(list)
        for r in records:
            if not r["area"] or not r["companion"] or (scope != "all" and r["grade"] not in GOOD):
                continue
            if scope.endswith("8650") and r["field"].startswith("8650"):
                continue
            groups[r["medium"], r["companion"]].append(r)
        for (medium, text), rows in sorted(groups.items()):
            pairs = [(a, b) for a, b in combinations(rows, 2) if a["area"] != b["area"] and
                     ("form" not in scope or same(a, b, "material", "form"))]
            if pairs:
                kept = {x["key"]: x for pair in pairs for x in pair}
                sides = {a["strokes"] == b["strokes"] for a, b in pairs}
                yield [scope, medium, text, len(kept), int(False in sides), int(True in sides),
                       " | ".join(f"{x['area']} {x['object']} ({x['key']}) = {x['strokes']}"
                                  for x in sorted(kept.values(), key=lambda x: (x["area"], x["key"])))]


def linked(fields, cat, clean):
    by_field = defaultdict(list)
    for k, meta in cat.items():
        if meta["site"] == "Harappa":
            by_field[meta["excavation"]].append(k)
    for r in manual("contexts"):
        keys = by_field[r["field"]]
        if len(keys) > 1:
            raise ValueError(keys)
        k = keys[0] if keys else None
        views = fields.get(k, [])
        texts = [q for q, key, *_ in clean if k == key]
        nums = [bars(q) for q in texts if bars(q)]
        other = [q for q in texts if not bars(q)]
        short = any(q in (("700", "004"), ("004", "700")) for q in texts)
        desc = r["description"]
        ceramic = "faience" in desc and "broken" not in desc
        paired = ceramic and len(views) == 2 and len(nums) == len(other) == 1
        designation = " ".join(other[0]) if paired else ""
        group = "same rectangle" if r["figure"] in ("DK13.46i", "DK13.46j", "DK13.46k") else designation
        yield [r["figure"], r["field"], r["lot"], k or "", views[0]["cisi"] if views else "",
               " | ".join(v["text"] for v in views), nums[0] if nums else "", 4 if short else "",
               int(paired), group, r["context"]]


def rooms(rows, records):
    by_id = {r["key"]: r for r in records}
    groups = defaultdict(list)
    for r in inputs("rooms"):
        if r["group"] in ("room", "scattered") and r["strokes"]:
            item = by_id[int(r["key"])]
            groups["Area J " + r["group"]].append((item, item["companion"]))
    for figure, _, _, k, _, _, _, _, eligible, design, _ in rows:
        if eligible:
            groups["Area C room 3" if figure.startswith("DK") else
                   "Trench 54 dump" if figure.startswith("MK10") else "Trench 54 other"].append((by_id[k], design))
    for name, cases in groups.items():
        for method in ("objects", "designs"):
            sample = [x for x, d in cases] if method == "objects" else list(
                {(d, x["strokes"]): x for x, d in cases}.values())
            test = [(x["strokes"], 2 if x["form"] in ("prism", "circular") else 3)
                    for x in sample if x["form"]]
            yield [name, method, *counts(sample), len(test), sum(a == b for a, b in test),
                   sum(a == 3 for a, b in test)]


def neighbors(records):
    for r in records:
        if r["medium"] != "relief" or not r["companion"]:
            continue
        q = r["companion"].split()
        if set(q).intersection({"151", "221", "222", "235"}) or q == ["520", "240"]:
            yield [r[h] for h in "key object field area form companion strokes".split()] + [
                int(q[:2] == ["151", "740"]), int("151" in q), int("235" in q)]


def editions(records, cat):
    """Keep printed stroke counts separate from catalogue and report assignments."""
    by_id = {r["key"]: r for r in records}
    printed = {}
    for x in manual("editions"):
        k = int(x["key"])
        if int(x["m77"] or 0) != int(cat[k]["m77id"]) or k in printed:
            raise ValueError(x)
        printed[k] = int(x["printed_strokes"]) if x["printed_strokes"] else None
    sample = [r for r in records if r["area"] == "F" and r["medium"] == "relief" and r["level"] in ("IV", "V")]
    if not all(r["key"] in printed for r in sample):
        raise ValueError("Incomplete edition coverage")
    return {k: n for k, n in printed.items() if n and by_id[k]["strokes"] != n}


def readings(records, changes):
    yield "digital", records
    yield "substitute disputed", [dict(r, strokes=changes.get(r["key"], r["strokes"])) for r in records]
    yield "omit disputed", [r for r in records if r["key"] not in changes]


def sensitivity(records, changes):
    for basis, rows in readings(records, changes):
        for level in ("IV", "V"):
            group = [r for r in rows if r["medium"] == "relief" and r["level"] in ("IV", "V")
                     and r["report_level"] == level]
            yield [basis, level, "all", *counts(group)]
            yield [basis, level, "faience rectangles",
                   *counts([r for r in group if r["report_form"] == "rectangle" and r["report_material"] == "Faience"])]


def repeated(text):
    tokens = [x for x in text.split() if int(x) > 39]
    return len(tokens) != len(set(tokens))


def probability(pools):
    """Exact distribution of hits sampling k from each pool without replacement."""
    dist = Counter({0: 1})
    for size, twos, k in pools:
        nxt = Counter()
        for a in range(max(0, k - size + twos), min(k, twos) + 1):
            ways = comb(twos, a) * comb(size - twos, k - a)
            for prev, weight in dist.items():
                nxt[prev + a] += ways * weight
        dist = nxt
    return {n: w / dist.total() for n, w in dist.items()}


def repetitions(records, changes):
    for basis, rows in readings(records, changes):
        for omit in (False, True):
            pools = defaultdict(set)
            for r in rows:
                text = r["companion"]
                if text and not (omit and r["object"] == "H-1906"):
                    pools[r["medium"], len(text.split())].add((text, r["strokes"]))
            tests = [(q, n) for p in pools.values() for q, n in p if repeated(q)]
            hits = sum(n == 2 for q, n in tests)
            sizes = [(len(p), sum(n == 2 for q, n in p), sum(repeated(q) for q, n in p))
                     for p in pools.values() if any(repeated(q) for q, n in p)]
            dist = probability(sizes)
            yield [basis, int(omit), sum(map(len, pools.values())), len(tests), hits,
                   round(sum(n * w for n, w in dist.items()), 4),
                   round(sum(w for n, w in dist.items() if n >= hits), 6),
                   " | ".join(f"{q} = {n}" for q, n in sorted(tests))]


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

    records = list(audit(list(index(fields, cat, clean))))
    table("records", " ".join(records[0]), (r.values() for r in records))
    stats = "n one two three four six share_two"
    table("strata", "basis medium subset level " + stats, strata(records))
    table("matches", "companion key_a key_b a b count_a count_b catalogue_form catalogue_form_area_level "
          "report_form_zone_level report_same_section_square gap_inches width_a_mm width_b_mm", matches(records))
    links = list(linked(fields, cat, clean))
    table("links", "figure field lot key object inscriptions long short paired_faience design context", links)
    table("groups", "group unit " + stats + " form_known shape_correct always_three", rooms(links, records))
    table("neighbors", "key object field area form companion strokes prefix_151_740 has_151 has_235", neighbors(records))
    table("transfer", "scope medium companion n varies repeats area_object_key_strokes", transfer(records))
    changes = editions(records, cat)
    table("sensitivity", "reading level subset " + stats, sensitivity(records, changes))
    table("repeats", "reading omit_H1906 distinct_pairs repeated twos expected upper_tail companions",
          repetitions(records, changes))
    print("Checked nine tables for Study 111.")


if __name__ == "__main__":
    main()
