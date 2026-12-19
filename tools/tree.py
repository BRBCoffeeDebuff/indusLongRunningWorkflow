"""Study 123. Relief tablet motifs and the two inscriptions on H-2021."""
import argparse
import csv
import io
import re
from collections import defaultdict
from pathlib import Path

from boundaries import GOOD, STUDIES, read

OUT = STUDIES / "123-tree"
PEAKS = {"460", "463"}
START = ("740", "752")


def normalize(q, merge):
    return tuple("460" if merge and a in PEAKS else a for a in q)


def primary(fields, clean, high=False):
    # Keep a record if it has a complete line of at least three signs.
    rows = defaultdict(set)
    for q, k, site, medium, grade in clean:
        m = fields[k][0]
        if (site == "Harappa" and m["type"] == "TAB:B" and len(q) >= 3
                and (not high or grade in GOOD)):
            rows[k].add(q)
    return {k: tuple(sorted(v)) for k, v in rows.items()}


def cases(fields, rows, unit):
    groups = defaultdict(list)
    for k, lines in rows.items():
        if fields[k][0]['symbol'] == "-":
            continue
        group = lines if unit == "design" else k
        groups[group].append(k)
    for keys in groups.values():
        motifs = {fields[k][0]['symbol'] for k in keys}
        lines = rows[keys[0]]
        signs = {s for q in lines for s in q}
        yield keys, lines, signs, motifs


def count(pool, sign, tag="Phyt"):
    # A design with even one non-Phyt example fails the unanimous prediction.
    hit = [x for x in pool if not sign.isdisjoint(x[2])]
    return [len(pool), sum(x[3] == {tag} for x in pool),
            sum(tag in x[3] for x in pool), len(hit),
            sum(x[3] == {tag} for x in hit), sum(tag in x[3] for x in hit),
            " ".join(map(str, sorted(k for x in hit for k in x[0])))]


def comparisons(fields, rows):
    for unit in ("record", "design"):
        pool = list(cases(fields, rows, unit))
        for name, keep in [
                ("all", lambda x: True),
                ("named_motifs", lambda x: "None" not in x[3]),
                ("contains_740", lambda x: "740" in x[2]),
                ("max_four", lambda x: max(map(len, x[1])) == 4),
                ("max_six", lambda x: max(map(len, x[1])) == 6),
                ("no_740_798", lambda x: not any(q[:2] == ("740", "798") for q in x[1])),
                ("no_495", lambda x: "495" not in x[2])]:
            yield [unit, name, *count(list(filter(keep, pool)), PEAKS)]
        for name in ["rectangular", "prism", "cylindrical"]:
            sub = {k: v for k, v in rows.items() if fields[k][0]["shape"] == name}
            yield [unit, name, *count(list(cases(fields, sub, unit)), PEAKS)]


def scan(fields, rows):
    for merge in (False, True):
        pool = list(cases(fields, rows, "design"))
        codes = {normalize((s,), merge)[0] for x in pool for s in x[2]}
        for s in sorted(codes):
            selected = PEAKS if merge and s == "460" else {s}
            hits = [x for x in pool if not selected.isdisjoint(x[2])]
            seen = set.union(*(x[3] for x in hits))
            yield [merge, "+".join(sorted(selected)), len(hits),
                   sum(x[3] == {"Phyt"} for x in hits), len(seen),
                   " | ".join(sorted(seen))]


def joinlines(lines):
    return " | ".join(" ".join(q) for q in lines)


def blocks(q):
    if q[:2] == START:
        for end in range(4, len(q) + 1):
            yield q[2:end]


def exchange(clean, fields, high, merge):
    lines = [(normalize(q, merge), k) for q, k, _, _, g in clean if not high or g in GOOD]
    stems = defaultdict(set)
    for q, k in lines:
        for b in blocks(q):
            stems[b].add(k)
    for block, owners in stems.items():
        # Exclude every object contributing this block after 740 752, even its other fields.
        matches = defaultdict(set)
        for q, k in lines:
            if k not in owners and q[1:1+len(block)] == block:
                matches[q[0], len(q) == 1+len(block)].add(k)
        if not matches:
            matches["-", False] = set()
        for (opener, end), keys in matches.items():
            yield [high, merge, " ".join(block), 601 in owners, " ".join(map(str, sorted(owners))),
                   opener, "none" if not keys else "end" if end else "continues",
                   " ".join(map(str, sorted(keys))), " ".join(fields[k][0]["cisi"] for k in sorted(keys))]


def alternatives(clean, high, merge):
    # Compare every two-sign opening to every single sign. The short line must end.
    endings = defaultdict(lambda: defaultdict(set))
    for q, k, *_, grade in clean:
        if len(q) >= 3 and (not high or grade in GOOD):
            q = normalize(q, merge)
            endings[q[1:]][q[0]].add(k)
    pairs = defaultdict(set)
    exact = defaultdict(set)
    for q, k, *_, grade in clean:
        if high and grade not in GOOD:
            continue
        q = normalize(q, merge)
        for end in range(4, len(q) + 1):
            block = q[2:end]
            for first, others in endings.get(block, {}).items():
                if others - {k}:
                    pair = (q[:2], first)
                    pairs[pair].add(block)
                    if end == len(q):
                        exact[pair].add(block)
    for pair, any_length in pairs.items():
        full = exact[pair]
        yield [high, merge, " ".join(pair[0]), pair[1], len(full), len(any_length),
               joinlines(sorted(full)), joinlines(sorted(any_length - full))]


def audit(fields, cat, rows, compared):
    for k, items in fields.items():
        m, v = items[0], cat.get(k, {})
        raw = [tuple(re.findall(r"\d{3}", part)) for r in items for part in r["text"].split("/")]
        peaks = any(PEAKS.intersection(q) for q in raw)
        if ((m["site"] == "Harappa" and m["type"] == "TAB:B") or k in compared or k in (194, 195) or
                (peaks and (m["type"].startswith("TAB") or m["site"] == "Harappa")) or
                any(x in r["text"] for r in items for x in ["070-255-832", "798-46", "460-495", "463-495"])):
            yield [k, m["cisi"], m["site"], m["type"], m["symbol"], v.get("symbol", ""),
                   m["condition"], m["shape"], v.get("material", ""), v.get("excavation", ""),
                   v.get("m77id", ""), m["area-section"], " | ".join(r["text"] for r in items),
                   v.get("text_code", ""), peaks, joinlines(rows.get(k, ()))]


def tables(fields, cat, clean):
    pools = {hi: primary(fields, clean, hi) for hi in (True, False)}
    swaps = [r for hi in pools for merge in (False, True)
             for r in exchange(clean, fields, hi, merge)]
    compared = {int(k) for row in swaps for col in (4, 7) for k in row[col].split()}
    yield "objects", "key cisi site type motif cat_motif grade shape material field m77 area raw cat_line peak_any eligible_lines", audit(fields, cat, pools[False], compared)
    yield "counts", "fair_plus unit subset total plant_only any_plant peak peak_plant_only peak_any_plant peak_keys", (
        [hi, *r] for hi, rows in pools.items() for r in comparisons(fields, rows))
    yield "scan", "fair_plus merge_peaks code designs plant_only motif_count motifs", (
        [hi, *r] for hi, rows in pools.items() for r in scan(fields, rows))
    yield "alternatives", "fair_plus merge_peaks double single full_blocks all_blocks full extra_only", (
        r for hi in pools for merge in (False, True) for r in alternatives(clean, hi, merge))
    yield "openings", "fair_plus merge_peaks block on_2021 after_double_keys single_opening result keys labels", swaps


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
