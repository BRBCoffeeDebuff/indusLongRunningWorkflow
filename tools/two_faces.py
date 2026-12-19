"""Study 121. Matching tablet fields to seals and comparing substitutions."""
import argparse
import csv
import io
from collections import defaultdict
from itertools import permutations
from pathlib import Path

from boundaries import GOOD, STUDIES, contains, read

OUT = STUDIES / "121-two-faces"
DIE = 3843
FISH = ("240",)
TRIO = ("798", "460", "350")
COMB = ("740", "100", "415")
show = " ".join


def samples(clean):
    yield "all", clean
    fair = [r for r in clean if r[-1] in GOOD]
    yield "fair", fair
    yield "split_191", [(tuple(y for x in q for y in (("190", "190") if x == "191" else (x,))),
                         k, s, m, g) for q, k, s, m, g in fair]
    yield "exclude_die", [r for r in fair if r[1] != DIE]
    yield "read_comb", [(COMB if k == DIE else q, k, s, m, g) for q, k, s, m, g in fair]
    yield "exclude_H1897", [r for r in fair if r[1] != 410]
    yield "MD", [r for r in fair if r[2] == "Mohenjo-daro"]
    yield "seals", [r for r in fair if r[3] == "SEAL"]
    yield "tablets", [r for r in fair if r[3] == "TAB"]


def index(rows):
    result = defaultdict(set)
    for q, k, *_ in rows:
        result[q].add(k)
    return result


def labels(keys, fields):
    return " ".join(fields[k][0]["cisi"] + "#" + str(k) for k in sorted(keys))


def cuts(line, width, margin):
    for i in range(margin, len(line)-width-margin+1):
        yield line[:i], line[i:i+width], line[i+width:]


def trial(a, b, margin, width):
    """Every eligible edit. A repeated window is another trial in the raw count."""
    for left, _, right in cuts(a, width, margin):
        for j in range(len(b)-2):
            part = b[j:j+3]
            if not contains(a, part):
                yield len(left), j, left+part+right


def pairs(rows):
    tablets = defaultdict(list)
    for text, key, site, kind, _ in rows:
        if kind == "TAB":
            tablets[key, site].append(text)
    for (key, site), lines in tablets.items():
        for a, b in permutations(lines, 2):
            if len(a) >= 2 and len(b) >= 3:
                yield key, site, a, b


def joins(rows, fields, grade):
    seals = index([r for r in rows if r[3] == "SEAL"])
    pool = list(pairs(rows))
    donors = defaultdict(set)
    for k, site, _, b in pool:
        donors[site, len(b)].add((k, b))
    for margin in (1, 2):
        for width in (0, 1, 2, 3):
            for mode in ("own", "other"):
                # For controls, preserve host, site and donor field length.
                count = hits = 0
                hosts, matches, proposals = set(), set(), set()
                for k, site, a, b in pool:
                    if len(a) < width+2*margin:
                        continue
                    options = [(k, b)] if mode == "own" else sorted(
                        x for x in donors[site, len(b)] if x[0] != k)
                    for other, source in options:
                        for i, j, q in trial(a, source, margin, width):
                            count += 1
                            hosts.add(k)
                            proposals.add(q)
                            if q in seals:
                                hits += 1
                                matches.add(q)
                                yield "hits", (grade, margin, width, mode, k, other,
                                               show(a), show(source), i+1, j+1, show(q),
                                               labels(seals[q], fields))
                yield "joins", (grade, margin, width, mode, len(hosts), count,
                                len(proposals), hits, len(matches))


def frames(lines, length, minimum=3):
    """Collect alternatives in the same full left and right context."""
    forms = defaultdict(set)
    for q in lines:
        for n in (1, length):
            if len(q)-n >= minimum:
                for a, x, b in cuts(q, n, 0):
                    forms[a, b].add(x)
    result = defaultdict(set)
    for frame, parts in forms.items():
        for x in parts:
            if len(x) == 1:
                for y in parts:
                    if len(y) == length and x[0] not in y:
                        result[x, y].add(frame)
    return result


def squares(lines):
    for q in lines:
        for n in (1, 2):
            if len(q) < 3+n:
                continue
            a, x, y = q[:-n-1], q[-n-1:-n], q[-n:]
            if x[0] != y[0] and a in lines and a+x in lines and a+y in lines:
                yield a, x, y


def opportunities(rows, fields, grade):
    """Which gaps match seals before looking at the donor text?"""
    seals = defaultdict(set)
    tablets = defaultdict(set)
    for q, k, site, kind, _ in rows:
        if kind == "SEAL":
            for left, trio, right in cuts(q, 3, 2):
                seals[left, right].add((trio, k))
        if kind == "TAB":
            for _, trio, _ in cuts(q, 3, 0):
                tablets[trio].add(k)
    for k, _, a, b in pairs(rows):
        for left, x, right in cuts(a, 1, 2):
            options = sorted((y, n) for y, n in seals[left, right] if not contains(a, y))
            yield (grade, k, show(a), show(b), len(left)+1, show(x), len(options),
                   " | ".join(show(y) for y, _ in options),
                   labels({n for y, n in options}, fields),
                   " | ".join(labels(tablets[y], fields) for y, _ in options))


def motifs(rows, fields):
    for q, k, site, kind, grade in rows:
        if kind == "SEAL" and (contains(q, TRIO) or contains(q, FISH)):
            m = fields[k][0]
            yield (k, m["cisi"], site, grade, m["symbol"], contains(q, FISH),
                   contains(q, TRIO), show(q))


def comparisons(rows, fields, grade):
    lines = index(rows)

    def ids(q):
        return labels(lines.get(q, ()), fields)

    blocks = list(squares(lines))
    for a, x, y in blocks:
        yield "squares", (grade, show(a), show(x), show(y), ids(a), ids(a+x), ids(a+y), ids(a+x+y))
    for length in (2, 3, 4):
        for minimum in (2, 3, 4):
            found = frames(lines, length, minimum)
            yield "variation", (grade, len(lines), len(blocks), length, minimum,
                                len(found), sum(len(v) >= 2 for v in found.values()),
                                len(found.get((FISH, TRIO), set())))
            if length == 3 and minimum == 3 and grade in ("all", "fair"):
                for (x, y), sites in found.items():
                    for a, b in sites:
                        yield "alternatives", (grade, show(x), show(y), len(sites), show(a),
                                               show(b), ids(a+x+b), ids(a+y+b))
    if grade in ("all", "fair"):
        for q in lines:
            for a, x, b in cuts(q, 1, 0):
                if x == FISH and a+b in lines:
                    yield "fish", (grade, show(a), show(b), ids(a+b), ids(q))


def companions(rows, fields):
    """Harappa fish and a separate field with only 700 and two to four strokes."""
    d = defaultdict(list)
    for q, k, site, kind, grade in rows:
        if site == "Harappa" and kind == "TAB":
            d[k].append(q)
    for k, lines in d.items():
        for a, b in permutations(lines, 2):
            if FISH[0] in a and len(b) == 2 and "700" in b:
                n = b[1] if b[0] == "700" else b[0]
                if n in ("032", "033", "034"):
                    m = fields[k][0]
                    yield (k, m["cisi"], m["condition"], show(a), a[-1] == FISH[0], show(b), int(n)-30)


def objects(fields, cat, clean):
    keys = {105, 405, 410, 459, 1168, 1345, 1602, 1672, 2306, 2365, 2671, 2956,
            3251, 3459, 3705, DIE, 316, 280, 3959, 2930, 1733}
    keys.update(r[0] for r in companions(clean, fields))
    for q, k, *_ in clean:
        if any(x in q for x in ("460", "463")) or q[:2] == ("740", "630"):
            keys.add(k)
    for k in keys:
        a, m = cat.get(k, {}), fields[k][0]
        yield (k, m["cisi"], m["site"], m["type"], m["condition"], m["material"],
               m["symbol"], *(a.get(v, "") for v in ("excavation", "id_no", "m77id",
               "area", "section", "block", "house", "room", "depth", "phase")),
               " | ".join(r["text"] for r in fields[k]))


def tables(fields, cat, clean):
    results = defaultdict(list)
    for grade, rows in samples(clean):
        for name, row in comparisons(rows, fields, grade):
            results[name].append(row)
        if grade in ("all", "fair", "split_191"):
            results["gaps"].extend(opportunities(rows, fields, grade))
            for name, row in joins(rows, fields, grade):
                results[name].append(row)
    yield "counts", "key label grade line last other strokes", companions(clean, fields)
    yield "motifs", "key label site grade motif fish trio line", motifs(clean, fields)
    yield "objects", "key label site type grade material symbol excavation reference M77 area section block house room level_ft phase fields", objects(fields, cat, clean)
    for name, header in [
        ("gaps", "sample key host_text donor_text replace_at removed possibilities triplets seals available_from"),
        ("joins", "sample margin removed donor tablets trials distinct_proposals hits distinct_matches"),
        ("hits", "sample margin removed donor key source_key host_text donor_text replace_at take_at result seals"),
        ("alternatives", "sample single three contexts left right single_objects three_objects"),
        ("variation", "sample lines squares length fixed_signs_min pairs repeated_pairs fish_trio_contexts"),
        ("squares", "sample base X Y base_only base_X base_Y base_X_Y"),
        ("fish", "sample left right without_240 with_240")
    ]:
        yield name, header, results[name]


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
