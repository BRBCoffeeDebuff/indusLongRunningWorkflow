"""Compare dimensions and outlines within the paired Harappa tablets, study 99."""
import argparse
import csv
import io
import re
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, permutations
from math import factorial
from pathlib import Path
from random import Random
from statistics import median

from harappa import GOOD, STUDIES, joined, paired, read, show, transfer

OUT = STUDIES / "099-size"
A = "400 740 176"
B = "400 740 178"
OMIT = {260, 1338, 1816, 5470}  # 2355 alternate, 2480 both entries, 1242 broken
METRICS = ("rectangle", "horizontal", "vertical", "thickness")


def num(s):
    return float(s) if s.replace(".", "", 1).isdigit() else 0


def records(fields, cat, pairs):
    for k, mound, tech, grade, design, n, marks in pairs:
        d, c = fields[k][0], cat.get(k, {})
        if c.get("site") != "Harappa" or (c.get("cisi", "").strip(" <>") or "-") != d["cisi"]:
            c = {}
        x, y, z = (num(d[s+"(mm)"]) for s in ("horizontal", "vertical", "thickness"))
        yield dict(key=k, label=d["cisi"], field=c.get("excavation", ""), raw=d["excavation-idno"],
                   area=d["area-section"], square=d["room-grid"], depth=d["depth"], time=d["time"],
                   phase=d["phase"], type=tech, grade=grade, shape=d["shape"], material=d["material"],
                   preservation=d["preservation"], design=joined(design), count=n, other_shape=c.get("shape", ""),
                   rectangle=round(x*y, 4), horizontal=x, vertical=y, thickness=z,
                   recorded_thickness=d["thickness(mm)"])


def eligible(r, test):
    if r["preservation"] != "complete" or r["shape"] in ("-", ""):
        return False
    if test in {"audit", "no2355", "merge", "stratum", "format_audit"} and r["key"] in OMIT:
        return False
    if test == "no2355" and r["key"] == 1836:
        return False
    if test == "fair" and r["grade"] not in GOOD:
        return False
    if test == "no_series" and r["design"] in (A, B):
        return False
    return True


def grouped(data, test, metric):
    groups = defaultdict(lambda: defaultdict(list))
    for r in data:
        if not eligible(r, test) or not r["rectangle"] or not r[metric] or r["material"] in ("-", ""):
            continue
        when = "all" if test in {"undated", "length_all"} else r["time"]
        if when in ("-", ""):
            continue
        t = r["design"]
        if test == "reverse":
            t = min(t, joined(t.split()[::-1]))
        if test == "merge" and t == B:
            t = A
        if test in {"length", "length_all"}:
            t = str(len(t.split()))
        if test == "stratum":
            if not r["phase"].startswith("Stratum ") or r["area"] in ("-", "--"):
                continue
            when += " " + r["phase"] + " " + r["area"]
        groups[t, r["type"], r["material"], r["shape"], when][r["count"]].append(r)
    return groups


def signed(z):
    pairs = list(combinations(z, 2))
    return Fraction(sum((b > a)-(b < a) for a, b in pairs), len(pairs))


def measure(data):
    results, comparisons = [], []
    for test in ["period", "audit", "no2355", "merge", "fair", "stratum", "undated",
                 "reverse", "length", "length_all"]:
        for metric in METRICS:
            groups = grouped(data, test, metric)
            multiple = {k: v for k, v in groups.items() if len(v) >= 2}
            # Length is a blocking variable in the two secondary comparisons.
            def unit(k):
                return k if test.startswith("length") else k[0]
            weights = Counter(unit(k) for k in multiple)
            total = sum(len(rows) for group in groups.values() for rows in group.values())
            used = sum(len(rows) for group in multiple.values() for rows in group.values())
            observed, distribution = Fraction(0), Counter({Fraction(0): 1})
            for key, levels in sorted(multiple.items()):
                ns = sorted(levels)
                med = {n: round(median(r[metric] for r in levels[n]), 6) for n in ns}
                norm = weights[unit(key)] * len(weights)
                observed += signed(med.values()) / norm
                perm = Counter(signed(p)/norm for p in permutations(med.values()))
                assert sum(perm.values()) == factorial(len(ns))
                new = Counter()
                for old, ways in distribution.items():
                    for change, count in perm.items():
                        new[old+change] += ways*count
                distribution = new
                for a, b in combinations(ns, 2):
                    x, y = med[a], med[b]
                    low, high = ([v[metric] for v in levels[n]] for n in (a, b))
                    comparisons.append([test, metric, *key, a, b, x, y, round(y/x, 5),
                                        round(b/a, 5), round(abs(y*a/(x*b)-1), 5),
                                        int(max(low) >= min(high) and max(high) >= min(low)),
                                        *(show(r["key"] for r in levels[n]) for n in (a, b))])
            possible = sum(distribution.values())
            p = sum(v for s, v in distribution.items() if abs(s) >= abs(observed))/possible
            results.append([test, metric, total, used, len(multiple), len(weights),
                            str(observed) if weights else "", possible if weights else "",
                            round(p, 6) if weights else ""])
    return results, comparisons


def mode(vals):
    c = Counter(vals)
    return min(c, key=lambda n: (-c[n], n))


def formats(data):
    summary, predictions = [], []
    for test in ("all", "format_audit", "no_series", "fair"):
        for kind in ("TAB:I", "TAB:B"):
            grouped_records = defaultdict(list)
            for r in data:
                if r["type"] == kind and eligible(r, test):
                    grouped_records[r["design"], r["shape"], r["count"]].append(r["key"])
            tally = Counter()
            for (t, shape, n), keys in sorted(grouped_records.items()):
                train = [(s, x) for g, s, x in grouped_records if g != t]
                base = mode(x for s, x in train)
                matches = [x for s, x in train if s == shape]
                guess = mode(matches) if matches else base
                predictions.append([test, kind, t, shape, n, show(keys), base, guess, len(matches)])
                tally["base"] += n == base
                tally["shape"] += n == guess
                tally["fallback"] += not matches
                tally["gains"] += n == guess and n != base
                tally["losses"] += n != guess and n == base
            summary.append([test, kind, len(grouped_records), len({k[0] for k in grouped_records}),
                            *(tally[x] for x in ("base", "shape", "gains", "losses", "fallback"))])
    return summary, predictions


def repeated(data):
    """Check ties by holding out groups of designs together, and by geography."""
    def score(train, test):
        base = mode(n for _, _, n in train)
        by_shape = defaultdict(list)
        for _, shape, n in train:
            by_shape[shape].append(n)
        rules = {s: mode(ns) for s, ns in by_shape.items()}
        return [sum(n == base for _, _, n in test),
                sum(n == rules.get(s, base) for _, s, n in test),
                sum(s not in rules for _, s, _ in test)]
    for test in ("all", "no_series"):
        for kind in ("TAB:I", "TAB:B"):
            cases = defaultdict(set)
            for r in data:
                if r["type"] != kind or not eligible(r, test):
                    continue
                case = (r["design"], r["shape"], r["count"])
                cases["pooled"].add(case)
                if r["area"].startswith("F"):
                    cases["F"].add(case)
                if r["area"].startswith("E") and not r["area"].startswith(("ETTrench", "ET-")):
                    cases["E"].add(case)
            for src, dst in (("E", "F"), ("F", "E")):
                targets = {t for t, _, _ in cases[dst]}
                train = [x for x in cases[src] if x[0] not in targets]
                yield [test, kind, src, dst, 1, len(cases[dst]), *score(train, cases[dst]), ""]
            pool = sorted(cases["pooled"])
            ids = sorted({t for t, _, _ in pool})
            rng = Random(99)
            repeats = 500
            total = Counter()
            for _ in range(repeats):
                rng.shuffle(ids)
                folds = {t: i % 5 for i, t in enumerate(ids)}
                result = [0, 0, 0]
                for i in range(5):
                    train = [x for x in pool if folds[x[0]] != i]
                    target = [x for x in pool if folds[x[0]] == i]
                    result = [a+b for a, b in zip(result, score(train, target), strict=True)]
                total.update(dict(zip(("base", "shape", "fallback"), result)))
                total["wins"] += result[1] > result[0]
            yield [test, kind, "four_folds", "fifth", repeats, len(pool),
                   *(total[k]/repeats for k in ("base", "shape", "fallback")), total["wins"]]


def variants(fields, clean):
    for code in ("176", "178"):
        raw = [(k, r["text"]) for k, rows in fields.items() for r in rows
               if code in re.findall(r"\d{3}", r["text"])]
        designs = {t for t, *_ in clean if code in t}
        keys = {k for k, _ in raw}
        yield [code, len(raw), len(keys), len(designs), show(keys)]


def effects(clean, sample):
    for test in ("original", "omit_260", "omit_both", "merge_and_omit_260"):
        drop = {"original": set(), "omit_both": {260, 1836}}.get(test, {260})
        def recode(t):
            return tuple("176" if test.startswith("merge") and x == "178" else x for x in t)
        lines = {recode(t) for t, key, *_ in clean if key not in drop}
        subset = [(k, place, ty, grade, recode(t), n, m)
                  for k, place, ty, grade, t, n, m in sample if k not in drop]
        counts = defaultdict(set)
        for k, _, _, _, t, n, _ in subset:
            counts[t].add(n)
        scores, _ = transfer(subset)
        yield [test, len(lines), len(subset), len(counts), sum(map(len, counts.values())),
               sum(len(ns) > 1 for ns in counts.values()), *scores[0][10:12]]


def strata(data):
    with (OUT / "vats.csv").open() as src:
        entries = {int(row["key"]): row for row in csv.DictReader(src)}
    for r in data:
        if r["key"] not in entries:
            continue
        v = entries[r["key"]]
        assert r["field"] == v["field"] and r["label"] == v["label"]
        x, y = (float(Fraction(v[k])) for k in ("first_in", "second_in"))
        # Round-off example uses half a sixteenth of an inch on each reported axis.
        sizes = [round((x+eps)*(y+eps)*25.4**2, 4) for eps in (0, -1/32, 1/32)]
        yield [r["key"], r["label"], r["design"], r["count"], r["rectangle"], *sizes]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    fields, cat, clean = read(args.data)
    data = list(records(fields, cat, paired(fields, clean)))
    scores, ratios = measure(data)
    shape, trials = formats(data)
    tables = [
        ("signs", "code raw_fields keys complete_designs ids", variants(fields, clean)),
        ("editions", "test all_designs paired_keys companions combinations varied shared matched", effects(clean, paired(fields, clean))),
        ("register", "key label design count catalogue_mm2 narrative_mm2 lower_mm2 upper_mm2", strata(data)),
        ("dimensions", " ".join(data[0]), [r.values() for r in data]),
        ("size_test", "test metric eligible compared groups units signed_mean permutations two_sided", scores),
        ("ratios", "test metric design_or_length type material shape period lower higher median_low median_high "
         "size_ratio count_ratio absolute_relative_error overlapping_ranges keys_low keys_high", ratios),
        ("repeated", "test type train target partitions cases baseline correct fallback shape_wins", repeated(data)),
        ("format_test", "test type combinations designs baseline correct gains losses fallback", shape),
        ("predictions", "test type held_design shape actual keys baseline prediction matched_training_cases", trials),
    ]
    for name, header, rows in tables:
        buf = io.StringIO()
        writer = csv.writer(buf, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)
        path = OUT / (name+".csv")
        if args.write:
            path.write_text(buf.getvalue())
        if path.read_text() != buf.getvalue():
            raise ValueError("Mismatch in " + name)
        print("Verified", name)


if __name__ == "__main__":
    main()
