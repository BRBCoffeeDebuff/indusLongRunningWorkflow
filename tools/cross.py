"""Study 101. Check exchanges between paired fields and the association with a compact final group."""
import argparse
import csv
import io
import random
import re
from collections import defaultdict
from itertools import combinations_with_replacement
from pathlib import Path

from boundaries import GOOD, STUDIES, read

OUT = STUDIES / "101-cross"
SHORT = {f"{v:03d}" for v in (*range(3, 8), *range(12, 21), *range(25, 30), 59)}
CROSS = {"690", "692"}
ROOF = {"681", "687"}


def line(t):
    return " ".join(t)


def pair(ab):
    return " / ".join(map(line, ab))


def codes(t, mode):
    group = {"014", "025"} if mode == "small_mark" else SHORT if mode == "broad" else set()
    return tuple("S" if v in group else v for v in t)


def exchange(ab):
    a, b = ab
    for i in range(1, len(a)):
        for j in range(1, len(b)):
            if a[:i] == b[:j] or a[i:] == b[j:]:
                continue
            new = tuple(sorted((a[:i]+b[j:], b[:j]+a[i:])))
            if new != ab:
                yield i, j, new


def strict(fields, clean):
    texts = defaultdict(list)
    for t, k, *_ in clean:
        texts[k].append(t)
    return {k: tuple(sorted(ts)) for k, ts in texts.items() if len(ts) == len(fields[k]) == 2}


def comparisons(fields, clean, pairs):
    totals, results, split = [], [], []
    for scope in ("all", "harappa_incised", "fair_intact"):
        def accept(k):
            r = fields[k][0]
            return (scope == "all" or
                    (r["site"] == "Harappa" and r["type"] == "TAB:I" and
                     (scope != "fair_intact" or all(u["condition"] in GOOD and u["preservation"] == "complete"
                                                    for u in fields[k]))))

        def labels(keys):
            return " ".join(f"{k}:{fields[k][0]['cisi']}" for k in sorted(keys))

        index = defaultdict(set)
        for t, k, *_ in clean:
            if accept(k):
                index[t].add(k)
        for mode in ("exact", "small_mark", "broad"):
            designs = defaultdict(set)
            for k, ts in pairs.items():
                if accept(k):
                    designs[tuple(sorted(codes(t, mode) for t in ts))].add(k)
            swappable, both, separate = set(), set(), set()
            attempts = 0
            for ab, ids in sorted(designs.items()):
                for i, j, new in exchange(ab):
                    swappable.add(ab)
                    attempts += 1
                    if new in designs:
                        both.add(tuple(sorted((ab, new))))
                        if ab < new:
                            results.append([scope, mode, pair(ab), labels(ids), i, j, pair(new), labels(designs[new])])
                    if mode != "exact":
                        continue
                    x, y = new
                    first, second = index.get(x, set())-ids, index.get(y, set())-ids
                    if first and second:
                        separate.add(ab)
                        split.append([scope, pair(ab), labels(ids), i, j, line(x), labels(first),
                                      line(y), labels(second), int(new in designs)])
            totals.append([scope, mode, sum(map(len, designs.values())), len(designs), len(swappable), attempts,
                           len(both), len(separate) if mode == "exact" else ""])
    return totals, results, split


def twin(t):
    return len(t) == 2 and t[0] in CROSS and t[1] in ROOF


def group(t):
    return any(a == "032" and b in SHORT for a, b in zip(t, t[1:]))


def controls(fields, pairs):
    rows, scores = [], []
    for mode in ("all", "fair_intact", "outside_examples", "outside_fair"):
        pool = defaultdict(lambda: defaultdict(set))
        for k, ab in pairs.items():
            r = fields[k][0]
            if r["site"] != "Harappa" or r["type"] != "TAB:I":
                continue
            if mode.startswith("outside") and k in (640, 843, 1797):
                continue
            if "fair" in mode and not all(z["condition"] in GOOD and z["preservation"] == "complete"
                                          for z in fields[k]):
                continue
            for a, b in set((ab, ab[::-1])):
                if len(a) == 2:
                    pool[r["shape"], len(b)][a, b].add(k)
        n = hits = eligible = observed = expected = 0
        for (shape, size), designs in sorted(pool.items()):
            other = [(a, b) for a, b in designs if not twin(a)]
            matched = sum(group(b) for a, b in other)
            for (a, b), keys in sorted(designs.items()):
                if not twin(a):
                    continue
                n += 1
                hits += group(b)
                if other:
                    eligible += 1
                    observed += group(b)
                    expected += matched / len(other)
                rows.append([mode, line(a), line(b), " ".join(fields[k][0]["cisi"] for k in sorted(keys)),
                             shape, size, int(group(b)), matched, len(other)])
        scores.append([mode, n, hits, eligible, observed, f"{expected:.4f}"])
    return rows, scores


def witnesses(fields, cat, pairs):
    for k, records in sorted(fields.items()):
        r = records[0]
        if r["type"] != "TAB:I" or r["site"] != "Harappa":
            continue
        parts = [tuple(re.findall(r"\d{3}", p)) for z in records for p in z["text"].split("/")]
        if not any(ROOF.intersection(t) or group(t) or any(a == "740" and b == "032"
                       for a, b in zip(t, t[1:])) for t in parts):
            continue
        record = cat.get(k, {})
        if record.get("site") != r["site"] or record.get("cisi", "").strip("<> ") != r["cisi"]:
            record = {}
        yield [k, r["cisi"], r["area-section"], r["room-grid"], r["shape"], r["material"],
               r["condition"], r["preservation"], record.get("excavation", ""), record.get("m77id", ""),
               " / ".join(z["text"] for z in records), int(k in pairs), int(any(twin(t) for t in parts)),
               int(any(group(t) for t in parts))]


def randomization(fields, clean, pairs):
    """Keep the inventory fixed. Randomize partners between distinct field instances."""
    for scope in ("all", "harappa_incised"):
        def include(k):
            m = fields[k][0]
            return scope == "all" or (m["site"] == "Harappa" and m["type"] == "TAB:I")
        known = {t for t, k, *_ in clean if include(k)}
        sample = [(k, tuple(sorted(ts, key=len))) for k, ts in pairs.items() if include(k)]
        def can_swap(a, b):
            return any(x in known and y in known for _, _, (x, y) in exchange((a, b)))
        # Each swapped field differs from both originals, so any witness is on a different record.
        pool = sorted({t for k, ab in sample for t in ab})
        possible = {(a, b) for a, b in combinations_with_replacement(pool, 2) if can_swap(a, b)}
        observed = sum(tuple(sorted(ab)) in possible for _, ab in sample)
        for level in ("free", "lengths", "context"):
            groups = defaultdict(list)
            for k, ab in sample:
                r = fields[k][0]
                sizes = tuple(map(len, ab))
                metadata = (r["site"], r["type"], r["shape"]) if level == "context" else ()
                groups[() if level == "free" else sizes+metadata].append(ab)
            expected = 0
            eligible = slots = 0
            active = []
            for key, rows in groups.items():
                a, b = zip(*rows)
                equal = not key or key[0] == key[1]
                left, right = (a+b, a+b) if equal else (a, b)
                ways = {(i, j) for i, u in enumerate(left) for j, v in enumerate(right)
                        if (not equal or i != j) and tuple(sorted((u, v))) in possible}
                if not ways:
                    continue
                expected += len(ways)/(2*(len(right)-1) if equal else len(right))
                eligible += len(ways)//(2 if equal else 1)
                slots += len(rows)
                active.append((equal, list(range(len(right))), ways))
            rng = random.Random(101)
            hits = total = 0
            for trial in range(20000):
                score = 0
                for equal, indices, ways in active:
                    rng.shuffle(indices)
                    links = zip(indices[::2], indices[1::2]) if equal else enumerate(indices)
                    score += sum(p in ways for p in links)
                hits += score >= observed
                total += score
            yield [scope, level, len(sample), len(groups), slots, eligible, observed,
                   f"{expected:.6f}", 20000, f"{total/20000:.6f}", hits]


def prediction(fields, pairs):
    """List all training designs, including individual contributors to the common-sign baseline."""
    pool = defaultdict(set)
    for k, ab in pairs.items():
        r = fields[k][0]
        if r["site"] != "Harappa" or r["type"] != "TAB:I" or k == 778:
            continue
        for a, b in set((ab, ab[::-1])):
            if len(a) < 3 or a[:2] != ("400", "740"):
                continue
            rect = r["shape"] == "rectangular"
            tests = (("all", True), ("rectangle", rect), ("cross", rect and twin(b)),
                     ("same_reverse", rect and b == ("690", "687")),
                     ("cross_without_917", rect and twin(b) and k != 1797),
                     ("cross_without_2108", rect and twin(b) and k != 640))
            for key, include in tests:
                if include:
                    pool[key, a, b].add(k)
    for (test, a, b), keys in sorted(pool.items()):
        yield [test, line(a), line(b), a[2], " ".join(f"{k}:{fields[k][0]['cisi']}" for k in sorted(keys))]


def editions(fields, clean):
    """List possible H-304 whole-field parallels without substituting into the corpus."""
    for comb in (False, True):
        for cluster in ("059", "028"):
            design = (("400",) if comb else ()) + ("740", "032", cluster)
            keys = sorted({k for t, k, *_ in clean if k != 1326 and t == design})
            yield [int(comb), cluster, line(design), len(keys), " ".join(map(str, keys)),
                   " ".join(fields[k][0]["cisi"] for k in keys)]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    fields, cat, clean = read(args.data)
    pairs = strict(fields, clean)
    totals, results, split = comparisons(fields, clean, pairs)
    rows, scores = controls(fields, pairs)
    tables = [
        ("editions", "comb cluster design other_records keys labels", editions(fields, clean)),
        ("prediction", "sample design mate next records", prediction(fields, pairs)),
        ("randomization", "scope pooling keys strata active_keys possible_edges observed expected draws mean at_least_observed",
         randomization(fields, clean, pairs)),
        ("summary", "scope rule keys designs eligible_designs directed_cuts paired_exchanges separate_designs", totals),
        ("exchanges", "scope rule original records cut_first cut_second exchanged other_records", results),
        ("separate", "scope original records cut_first cut_second field1 records1 field2 records2 paired", split),
        ("controls", "sample pair other labels shape length hit control_hits controls", rows),
        ("association", "sample designs hits matched observed expected", scores),
        ("witnesses", "key label area grid shape material condition preservation excavation m77 raw clean_pair cross_pair cluster",
         witnesses(fields, cat, pairs)),
    ]
    for name, header, data in tables:
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(data)
        path = OUT / (name+".csv")
        if args.write:
            path.write_text(buf.getvalue(), encoding="utf-8")
        if buf.getvalue() != path.read_text(encoding="utf-8"):
            raise ValueError("Check "+name)
        print("Verified", name)


if __name__ == "__main__":
    main()
