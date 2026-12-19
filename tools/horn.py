"""Study 104. Check graphic groups, animal labels, stroke positions and rival divisions."""
import argparse
import csv
import io
import re
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations
from math import comb, factorial, prod
from pathlib import Path

from boundaries import read
from recount import STUDIES

OUT = STUDIES / "104-horn"
SIMPLE = {f"{i:03}" for i in [*range(1, 8), *range(31, 38), 39]}
BROAD = SIMPLE | {f"{i:03}" for i in [*range(12, 21), *range(25, 30)]}
BENT = set("491 493 494 495".split())
HORN = {"503"} | BENT | {"492"}
ANIMALS = set("Bull1 Gaur Zebu Elep Bull Rhin Goat Tigr Buff Gavi Bult Hare Ass Fish Bird Turt".split())
MEDIA = ("SEAL:S", "TAB:B", "TAB:C")
TRIALS = {"triangle": {"503"}, "curved": BENT, "one_bar": {"491"}, "expanded": BENT | {"492"}}
GROUPS = dict(TRIALS, bracket={"942"}, brackets={"942", "943"}, opposite={"940"})
FORMS = [("390", "003"), ("390", "004")]
TARGETS = {x + ("491",) for x in FORMS}


def join(items):
    return " ".join(map(str, sorted(set(items))))


def codes(text):
    return tuple(re.findall(r"\d{3}", text))


def motif(r):
    return r["symbol"].split(":")[0]


def citations(fields, cat):
    # Six plate references do not have a CISI identifier in the list.
    objects = {r["cisi"].strip().lstrip("<"): k for k, r in cat.items() if r["cisi"].strip()}
    for k, rows in fields.items():
        if rows[0]["cisi"].strip() not in ("", "-"):
            objects[rows[0]["cisi"].strip()] = k
    for tag, key in [("XCIII.9", 2275), ("CIII.1", 2308), ("CXVII.7", 2522),
                     ("CXVII.8", 3023), ("CXVII.12", 2458), ("CXVIII.4", 2520)]:
        objects[tag] = key
    inventory = {
        "412": ("M-14 M-29 M-30 M-58 M-101 M-245 M-246 M-678 M-809 M-859 M-861 M-937 M-961 "
                "M-1095 M-362 M-374 M-1307 M-1318 M-1353 M-1363 XCIII.9 CIII.1 CXVII.7 CXVII.8 "
                "CXVII.12 CXVIII.4 H-13 H-139 H-157 H-174 H-187 H-408 H-453 H-523 H-599 H-707 "
                "H-708 H-709 H-710 H-712 H-641 H-666 L-10 L-20 L-78 K-89 Ad-4 Ad-8"),
        "417": "M-740 M-325 M-196 M-1322 H-70 H-612 H-900 H-901 L-20 K-28 K-63 K-89 C-20 Ns-8 Ns-9",
        "425": "M-331",
    }
    for number, items in inventory.items():
        expected = {"412": {"503"}, "417": BENT, "425": {"492"}}[number]
        for name in items.split():
            k = objects[name]
            rows = fields.get(k, [])
            seen = set().union(*(codes(r["text"]) for r in rows))
            js = set(codes(cat[k]["text_code"]))
            status = ("no field" if not rows else "match" if expected & seen
                      else "different candidate" if seen & HORN else "none")
            yield [number, name, k, cat[k]["excavation"], join(seen & HORN), join(js & HORN),
                   status, " ".join(r["text"] for r in rows), cat[k]["text_code"]]


def context(fields, clean):
    by_key = defaultdict(set)
    for q, k, *_ in clean:
        by_key[k].add(q)
    for title, group in GROUPS.items():
        for sample in ("inclusive", "screened"):
            hit = set()
            for k, rows in fields.items():
                seqs = [codes(r["text"]) for r in rows] if sample == "inclusive" else by_key[k]
                if any(group.intersection(t) for t in seqs):
                    hit.add(k)
            for medium in ("all", *MEDIA):
                base = {k for k, rs in fields.items() if (medium == "all" or rs[0]["type"] == medium)
                        and (sample == "inclusive" or by_key[k])}
                labeled = {k for k in base if motif(fields[k][0]) in ANIMALS}
                rhino = {k for k in labeled if motif(fields[k][0]) == "Rhin"}
                freq = Counter(motif(fields[k][0]) for k in labeled & hit)
                yield [title, sample, medium, len(base), len(labeled), len(rhino), len(hit & base),
                       len(hit & labeled), len(hit & rhino), join(hit & rhino),
                       " ".join(f"{m}={n}" for m, n in sorted(freq.items()))]


def specificity(fields, clean):
    # Motifs in this export are assigned to keys. Require one field or
    # exact copies of it to avoid assigning a motif to the wrong field.
    by_key = defaultdict(list)
    for q, k, *_ in clean:
        by_key[k].append(q)
    groups = defaultdict(set)
    for k, lines in by_key.items():
        r = fields[k][0]
        if (r["type"] not in MEDIA or motif(r) not in ANIMALS or len(set(lines)) != 1
                or len(lines) != len(fields[k])):
            continue
        for x in set(lines[0]):
            groups[r["type"], x].add(k)
    for (medium, x), keys in sorted(groups.items()):
        if len(keys) < 2:
            continue
        shapes = {by_key[k][0] for k in keys}
        sites = {fields[k][0]["site"] for k in keys}
        labs = {motif(fields[k][0]) for k in keys}
        yield [medium, x, len(keys), len(shapes), len(sites), len(labs), join(labs), join(keys)]


def events(fields, clean):
    # Collapse copies within site and exact object type only for matching.
    blocks = defaultdict(lambda: defaultdict(set))
    for q, k, site, *_ in clean:
        blocks[site, fields[k][0]["type"], len(q)][q].add(k)
    for name, group in TRIALS.items():
        for (site, medium, n), lines in sorted(blocks.items()):
            comparison = [q for q in lines if not group.intersection(q)]
            for q, keys in sorted(lines.items()):
                for i, x in enumerate(q):
                    if x not in group:
                        continue
                    for step, direction in [(-1, "left"), (1, "right")]:
                        j = i + step
                        if not 0 <= j < n:
                            continue
                        other = [q[h + step] for h, y in enumerate(q) if y not in group
                                 and 0 <= h + step < n]
                        for scope, strokes in [("row", SIMPLE), ("wide", BROAD)]:
                            yield [name, scope, direction, site, medium, " ".join(q), i + 1,
                                   q[j], int(q[j] in strokes), len(keys), len(other),
                                   sum(t in strokes for t in other), len(comparison),
                                   sum(v[j] in strokes for v in comparison), join(keys)]


def totals(rows):
    tests = defaultdict(list)
    for name, scope, direction, site, med, q, pos, x, yes, copies, others, inside, n, hits, keys in rows:
        tests[name, scope, direction].append((q, pos, yes, copies, others, inside, n, hits))
    for desc, rows in sorted(tests.items()):
        unique = {(q, i): yes for q, i, yes, *_ in rows}
        summary = [*desc, sum(r[3] for r in rows), sum(r[2]*r[3] for r in rows),
                   len(unique), sum(unique.values()), len(rows), sum(r[2] for r in rows)]
        for idx in (4, 6):
            usable = [r for r in rows if r[idx]]
            summary.extend([len(usable), sum(r[2] for r in usable),
                            round(sum(r[idx+1]/r[idx] for r in usable), 4)])
        yield summary


def allocations(degrees, size):
    """Choose labeled rows by remaining degree and count equivalent choices."""
    bins = sorted(Counter(n for n in degrees if n).items(), reverse=True)

    def choose(i, need, left, ways):
        if i == len(bins):
            if not need:
                yield tuple(sorted(x for x in left if x)), ways
            return
        d, n = bins[i]
        for m in range(min(n, need) + 1):
            yield from choose(i + 1, need - m, left + [d] * (n - m) + [d - 1] * m,
                              ways * comb(n, m))
    yield from choose(0, size, [], 1)


def distribution(lines):
    """Count binary incidence tables by overlap of two marked rows."""
    row = Counter(q[1] for q in lines)
    a, b = (row.pop(sign, 0) for sign in ("003", "004"))
    columns = sorted(Counter(q[2:] for q in lines).values(), reverse=True)

    @cache
    def solve(i, a, b, rest):
        n = len(columns) - i
        if max((a, b, *rest)) > n:
            return ()
        if not n or columns[i] == 1:
            # Assign the remaining labeled singleton columns as a multiset.
            return ((0, factorial(n) // prod(factorial(x) for x in (a, b, *rest))),)
        ways = Counter()
        for u in range(min(a, 1) + 1):
            for v in range(min(b, 1) + 1):
                for left, mult in allocations(rest, columns[i] - u - v):
                    for common, count in solve(i + 1, a - u, b - v, left):
                        ways[common + u*v] += count * mult
        return tuple(ways.items())

    return dict(solve(0, a, b, tuple(sorted(row.values()))))


def compare(name, lines):
    by_start = defaultdict(lambda: defaultdict(set))
    for q in lines:
        if len(q) >= 2:
            by_start[q[0]][q[1]].add(q[2:])
    scores = Counter()
    for start, middles in by_start.items():
        for x, y in combinations(sorted(middles), 2):
            if (start, x, y) != ("390", "003", "004"):
                scores[len(middles[x] & middles[y])] += 1
    group = by_start["390"]
    observed = len(group["003"] & group["004"])
    counts = [len(group["003"]), len(group["004"]), observed, max(scores),
              sum(v for k, v in scores.items() if k > 0), sum(v for k, v in scores.items() if k >= observed)]
    for model, grouping in [("overall", lambda q: None), ("length", len),
                            ("length_and_next", lambda q: (len(q), q[2:3]))]:
        strata = defaultdict(set)
        for q in lines:
            if len(q) >= 2 and q[0] == "390":
                strata[grouping(q)].add(q)
        dist = {0: 1}
        for designs in strata.values():
            out = Counter()
            sub = distribution(designs)
            for x, a in dist.items():
                for y, b in sub.items():
                    out[x + y] += a * b
            dist = out
        assert dist[observed]
        total = sum(dist.values())
        yield [name, *counts, model, total, min(dist), max(dist),
               round(sum(x * v for x, v in dist.items()) / total, 5),
               round(sum(v for x, v in dist.items() if x >= observed) / total, 6),
               " ".join(f"{x}={v}" for x, v in sorted(dist.items()))]


def fork(fields, cat, clean, comparisons):
    index = defaultdict(set)
    for q, k, *_ in clean:
        index[q].add(k)
    for name in ("all", "square", "strict", "strict_without_951", "agreement"):
        def keep(k, q):
            m = fields[k][0]
            if name == "all":
                return True
            if name == "strict_without_951" and k == 951:
                return False
            if name == "agreement" and cat.get(k, {}).get("text_code") != "+" + "-".join(q) + "+":
                return False
            return m["type"] == "SEAL:S" and (name == "square" or
                    (m["condition"] in {"Fair", "Good", "Fine"} and m["dir."] == "R/L"))
        by_q = {q: {k for k in ks if keep(k, q)} for q, ks in index.items()}
        by_q = {q: ks for q, ks in by_q.items() if ks}
        comparisons.extend(compare(name, by_q))
        tails = [{q[2:] for q in by_q if q[:2] == pair} for pair in FORMS]
        for tail in sorted(set.union(*tails)):
            a, b = (by_q.get(pair + tail, set()) for pair in FORMS)
            yield [name, " ".join(tail) or "end", int(bool(a and b)), join(a), join(b),
                   join(fields[k][0]["site"] for k in a), join(fields[k][0]["site"] for k in b)]


def split(clean):
    designs = {q for q, *_ in clean} - TARGETS
    for side in FORMS:
        target = side + ("491",)
        for i in [1, 2]:
            a, b = target[:i], target[i:]
            after = {q[i:] for q in designs if q[:i] == a}
            before = {q[:-len(b)] for q in designs if q[-len(b):] == b}
            yield [" ".join(target), " ".join(a), " ".join(b), int(a in designs),
                   int(b in designs), len(after - {()}), len(before - {()})]


def sensitivity(fields, clean):
    # Repeat the positional comparison with the same rules for target
    # and comparison fields. Separate counting stacked forms from
    # excluding objects where a published reading is in doubt.
    for label in ("all", "restricted", "square", "restricted_square"):
        sample = [(q, k, site, ty, grade) for q, k, site, ty, grade in clean
                  if ("square" not in label or fields[k][0]["type"] == "SEAL:S")
                  and ("restricted" not in label or
                       (k != 2499 and grade in ("Good", "Fair", "Fine")
                        and fields[k][0]["dir."] == "R/L"))]
        for r in totals(list(events(fields, sample))):
            if r[0] in {"triangle", "curved"} and r[2] == "left":
                yield [label, *r]


def gaps(fields, clean):
    # Could we actually predict 003 or 004 inside these designs?
    # No left/right edge variants, no partial sequences.
    designs = defaultdict(set)
    for q, k, *_ in clean:
        if q and q[0] == "390" and len(q) > 1:
            designs[q].add(k)
    for tail in sorted({q[2:] for q in designs if q[:2] == FORMS[0]}
                       & {q[2:] for q in designs if q[:2] == FORMS[1]}):
        for q in sorted(designs):
            if q[2:] == tail:
                keys = designs[q]
                yield [" ".join(tail) or "end", q[1], len(keys), join(keys),
                       join(fields[k][0]["cisi"] for k in keys)]


def witnesses(fields, cat, keep):
    for k, rows in fields.items():
        if k not in keep and not any((HORN | {"940", "942", "943"}).intersection(codes(r["text"]))
                                     for r in rows):
            continue
        r, j = rows[0], cat.get(k, {})
        yield [k, r["cisi"], r["site"], r["type"], r["material"], r["condition"], r["dir."],
               r["symbol"], j.get("excavation"), j.get("m77id"), " ".join(x["text"] for x in rows),
               j.get("text_code"), r["excavation-idno"], j.get("id_no")]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    fields, cat, clean = read(args.data)
    inventory = list(citations(fields, cat))
    assert Counter(r[0] for r in inventory) == {"412": 48, "417": 15, "425": 1}
    controls = list(specificity(fields, clean))
    counts = list(events(fields, clean))
    comparisons = []
    tails = list(fork(fields, cat, clean, comparisons))
    keep = {2797, 1644} | {r[2] for r in inventory}
    keep.update(int(k) for r in tails for v in r[3:5] for k in v.split())
    test = list(gaps(fields, clean))
    keep.update(int(k) for r in test for k in r[3].split())
    keep.update(int(k) for r in controls if r[0] in ("TAB:B", "TAB:C") for k in r[-1].split())
    total_names = ("group strokes side copies hits unique unique_hits blocks block_hits "
                   "within_eligible within_observed within_expected matched_eligible matched_observed matched_expected")
    tables = [
        ("inventory", "wells reference key find csv_signs js_signs finding csv_fields js_field", inventory),
        ("animals", "group sample medium keys labeled rhinos group_keys group_labeled group_rhinos rhino_keys labels",
         context(fields, clean)),
        ("specificity", "medium sign keys designs sites labels motifs records", controls),
        ("positions", "group strokes side site medium design position neighbor stroke copies "
         "within within_hits matched matched_hits keys", counts),
        ("counts", total_names, totals(counts)),
        ("sensitivity", "scope " + total_names, sensitivity(fields, clean)),
        ("alternatives", "continuation middle count keys labels", test),
        ("endings", "scope continuation both keys_three keys_four sites_three sites_four", tails),
        ("overlap", "scope three four shared other_best other_pairs other_at_least model tables "
                    "minimum maximum expected fraction_at_least distribution", comparisons),
        ("division", "target first second first_alone second_alone following_designs preceding_designs", split(clean)),
        ("records", "key cisi site medium material grade direction label field m77 csv_fields js_field csv_id js_id",
         witnesses(fields, cat, keep)),
    ]
    for name, header, data in tables:
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(data)
        path = OUT / (name + ".csv")
        if args.write:
            path.write_text(buf.getvalue(), encoding="utf-8")
        if buf.getvalue() != path.read_text(encoding="utf-8"):
            raise ValueError("Check " + name)
        print("Verified", name)


if __name__ == "__main__":
    main()
