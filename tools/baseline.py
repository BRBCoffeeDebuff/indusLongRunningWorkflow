"""Rebuild Study 93's Indus results using a single pinned file, without the working graph."""
import argparse
import csv
import hashlib
import io
from collections import Counter, defaultdict
from itertools import product
from math import prod
from pathlib import Path

from recount import DISC, DISC_FAMILY, STUDIES, contains, load, orders

OUT = STUDIES / "093-discs"
GOOD = {"Fine", "Good", "Fair"}


def verify(name, header, rows, write=False):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(header.split())
    w.writerows(rows)
    target = OUT / (name+".csv")
    if write:
        target.write_text(buf.getvalue(), encoding="utf-8")
    if target.read_text(encoding="utf-8") != buf.getvalue():
        raise ValueError(f"Unexpected results in {target}")
    print("Verified", name)


def rotations(t):
    return sorted({u[i:]+u[:i] for u in (t, t[::-1]) for i in range(len(t))})


def edges(t):
    return list(zip(("#",)+t, t+("#",)))


def rank(t, counts):
    candidates = rotations(t)
    scores = {}
    for seq in candidates:
        freq = [counts[x] for x in edges(seq)]
        scores[seq] = (sum(n > 0 for n in freq[1:-1]), prod(n+1 for n in freq[1:-1]),
                       prod(n+1 for n in freq))
    for j, method in enumerate(("supported", "product", "with_edges")):
        top = max(x[j] for x in scores.values())
        best = [q for q in candidates if scores[q][j] == top]
        yield [method, len(candidates), len(best), int(t in best), int(t in best)/len(best),
               1+sum(x[j] > scores[t][j] for x in scores.values()), " ".join(best[0])]


def check_orders(lines, meta):
    seams, ranks, recovery = [], [], []
    by_design = defaultdict(list)
    for t, k, *_ in lines:
        by_design[t].append(meta[k][0])
    for mode in ("all", "seals", "outside", "fair", "tablets", "no_long"):
        pool = {t for t, k, site, carrier, grade in lines
                if meta[k][0]["cisi"] not in DISC_FAMILY
                and not (mode == "seals" and carrier != "SEAL")
                and not (mode == "outside" and site == "Harappa")
                and not (mode == "fair" and grade not in GOOD)
                and not (mode == "tablets" and carrier != "TAB")
                and not (mode == "no_long" and any(contains(t, DISC[i:i+4]) for i in range(4)))}
        counts = Counter(edge for t in pool for edge in edges(t))
        for a, b in zip(DISC, DISC[1:]+DISC[:1]):
            seams.append([mode, a, b, counts[a, b], counts[b, a], counts["#", a], counts[a, "#"]])
        ranks.extend([[mode, len(pool), *v] for v in rank(DISC, counts)])
        if mode not in ("all", "seals"):
            continue
        trials = defaultdict(list)
        for t, records in sorted(by_design.items()):
            if t == DISC or not 4 <= len(t) <= 9 or len(set(t)) != len(t):
                continue
            hidden = counts.copy()
            for sequence in set(rotations(t)) & pool:
                hidden.subtract(edges(sequence))
            tabs = [r for r in records if r["type"].split(":")[0] == "TAB"]
            for method, n, ties, best, credit, *_ in rank(t, hidden):
                cases = (True, bool(tabs), any(r["shape"] == "circular" for r in tabs),
                         len(t) == 7, len(t) == 7 and bool(tabs))
                names = ("all", "tablets", "circular", "seven", "seven_tablets")
                for name, include in zip(names, cases):
                    if include:
                        trials[name, method].append((int(best and ties == 1), best, credit, 1/n))
        for group, method in product(("all", "tablets", "circular", "seven", "seven_tablets"),
                                     ("supported", "product", "with_edges")):
            rows = trials[group, method]
            recovery.append([mode, group, method, len(rows), *(round(sum(c), 3) for c in zip(*rows))])
    return seams, ranks, recovery


def count(t):
    if len(t) == 2 and "700" in t:
        return sum(int(code)-30 for code in t if 31 <= int(code) <= 39)
    return 0


def strokes(code):
    n = int(code)
    if 1 <= n <= 7:
        return n
    if 12 <= n <= 20:
        return n-10
    if 31 <= n <= 37 or n == 39:
        return n-30
    return 0


def faces(lines, fields):
    tablets = defaultdict(list)
    for t, k, site, carrier, _ in lines:
        if site == "Harappa" and carrier == "TAB":
            tablets[k].append(t)
    sample, bearers = [], defaultdict(set)
    for k, rows in sorted(tablets.items()):
        marks = [t for t in rows if count(t)]
        if len(rows) != len(fields[k]) or len(marks) != 1:
            continue
        other = tuple(sorted(t for t in rows if not count(t)))
        n = count(marks[0])
        sample.append((k, other, n, marks[0][0] == "700"))
        for t in other:
            for a, b in zip(t, t[1:]):
                if a in ("154", "156") and strokes(b):
                    bearers[a, strokes(b), n, other].add(k)
    rates = [[a, b, n, " / ".join(" ".join(t) for t in other), len(keys),
              " ".join(str(k) for k in sorted(keys)), " ".join(fields[k][0]["cisi"] for k in sorted(keys))]
             for (a, b, n, other), keys in bearers.items()]
    contrasts = []
    for mode, quality, match in product(("two", "mirror", "three"),
                                        ("all", "fair", "intact", "no_core", "sameorder"),
                                        ("bare", "technique", "outline", "physical", "mound")):
        groups = defaultdict(list)
        for k, t, n, order in sample:
            if len(t) != (2 if mode == "three" else 1):
                continue
            r = fields[k][0]
            # Historical filled() excluded 0 here, leaving only the 700-first cases.
            if quality == "sameorder" and not order:
                continue
            if quality == "fair" and r["condition"] not in GOOD:
                continue
            if quality == "intact" and not all(x["condition"] in GOOD and x["preservation"] == "complete"
                                               for x in fields[k]):
                continue
            if quality == "no_core" and (k in (382, 921, 569, 1273) or
                                         any("400-740-176" in x["text"] for x in fields[k])):
                continue
            if mode == "mirror":
                t = tuple(sorted(min(q, q[::-1]) for q in t))
            # Reproduce the historical prefix rule, including ETrench as ET here only.
            area = next((a for a in ("ET", "E", "F", "AB", "D") if r["area-section"].startswith(a)), "")
            controls = (r["type"], r["shape"], r["cross-section"], r["material"], area)
            attrs = controls[:{"bare": 0, "technique": 1, "outline": 2, "physical": 4, "mound": 5}[match]]
            if all(x and x != "-" for x in attrs):
                groups[t, attrs, order if quality == "sameorder" else None].append(n)
        repeated = {g: set(v) for g, v in groups.items() if len(v) > 1}
        varied = {g: v for g, v in repeated.items() if len(v) > 1}
        contrasts.append([mode, quality, match, sum(map(len, groups.values())), len(groups), len(repeated),
                          len(varied), sum({3, 4} <= v for v in varied.values()),
                          sum({2, 3} <= v for v in varied.values()), len({g[0] for g in varied})])
    return contrasts, rates


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    canonical = load(args.csv)
    fields = defaultdict(list)
    clean = []
    with args.csv.open(encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            k = int(r["id"].split(".")[0])
            if k == 6000:
                continue
            fields[k].append(r)
            t = r["text"]
            if r["complete"] == "Y" and t.startswith("+") and t.endswith("+"):
                seq = tuple(t[1:-1].split("-"))
                if all(len(x) == 3 and x.isdecimal() and x not in ("000", "999") for x in seq):
                    m = fields[k][0]
                    clean.append((seq, k, m["site"], m["type"].split(":")[0], m["condition"]))
    assert [(t, fields[k][0]["cisi"], *v) for t, k, *v in clean] == canonical
    assert len(fields) == 4694 and sum(map(len, fields.values())) == 5679
    for line in (OUT/"plan.sha256").read_text().splitlines():
        digest, name = line.split()
        assert hashlib.sha256((OUT/name).read_bytes()).hexdigest() == digest
    with (OUT/"readings.csv").open() as src:
        for row in csv.DictReader(src):
            assert not row["confirmed_word"] and all(int(k) in fields for k in row["keys"].split())
    seams, ranks, recovery = check_orders(clean, fields)
    contrasts, rates = faces(clean, fields)
    tables = [
        ("orders", "order supported pair_counts H-762 H-763", orders(canonical)),
        ("seams", "reference left right forward reverse starts_left ends_left", seams),
        ("ranking", "reference designs method options ties among_best credit rank first_top", ranks),
        ("recovery", "reference group method n unique_correct among_best tie_credit chance", recovery),
        ("contrasts", "sample quality match keys groups repeated variable three_four two_three distinct_variable", contrasts),
        ("rates", "bearer persons counter pattern n keys names", rates),
    ]
    for name, header, rows in tables:
        verify(name, header, rows, args.write)
    print("4,694 keys · 5,679 fields · 3,591 clean fields · 2,157 distinct complete designs")


if __name__ == "__main__":
    main()
