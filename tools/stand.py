"""Study 112. Can the mark in front of the animal enter the inscription?"""
import argparse
import csv
import io
import re
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from boundaries import GOOD, read
from recount import STUDIES, contains

ROOT = STUDIES / "112-stand"
CHOICES = ("390", "520")
MEDIA = ("SEAL", "TAB")


def separate(fields, cat):
    """Use the union for exclusions. Keep source disagreements visible."""
    for k in sorted(set(fields) | set(cat), key=lambda x: (isinstance(x, str), x)):
        meta = cat.get(k, {})
        rows = fields.get(k, [])
        labels = [meta.get("cult", ""), meta.get("cult_object", ""),
                  " ".join(sorted(set(r["cult"] or "" for r in rows)))]
        if any(re.search(r"\bS\d{3}\b", code) for code in labels):
            yield k, labels


def query_set(fields, cat, clean, exclusions):
    query = {}
    for k in exclusions:
        code = cat.get(k, {}).get("cult", "")
        if code in {"S" + c for c in CHOICES}:
            (row, site), = [(q, s) for q, key, s, m, _ in clean if key == k and m == "SEAL"]
            assert len(fields[k]) == 1
            query[k] = (row, site, code[1:])
    return query


def ledger(fields, cat, excluded, queries):
    for k, labels in excluded.items():
        meta = cat.get(k, {})
        rows = fields.get(k, [])
        main = rows[0] if rows else {}
        yield [k, main.get("site", meta.get("site")), main.get("cisi", meta.get("cisi", "").strip("< ")),
               meta.get("id_no", ""), meta.get("excavation", ""), meta.get("symbol", ""),
               main.get("symbol", ""), *labels, meta.get("text_code", ""), " | ".join(r["text"] for r in rows),
               main.get("condition", ""), meta.get("area", ""), meta.get("section", ""), meta.get("house", ""),
               meta.get("room", ""), meta.get("notes", ""), int(k in queries)]


def inserts(q, sign):
    return {q[:i] + (sign,) + q[i:] for i in range(len(q) + 1)}


def supported(q, sign, v):
    """Whole, block and one neighbouring pair. Require a neighbour from the original row."""
    if sign not in v:
        return False, False, False
    pairs = {(x, sign) for x in q} | {(sign, x) for x in q}
    if not any(p in pairs for p in zip(v, v[1:])):
        return False, False, False
    options = inserts(q, sign)
    return v in options, any(contains(v, w) for w in options), True


def compare(queries, base, fields):
    for k, (q, site, observed) in queries.items():
        for medium in MEDIA:
            pool = [(v, j) for v, j, s, m, _ in base if s != site and m == medium]
            for cand in CHOICES:
                pairs, hits = set(), []
                for v, j in pool:
                    exact, block, near = supported(q, cand, v)
                    if near:
                        pairs.add(v)
                        if block or supported(q[::-1], cand, v)[1]:
                            hits.append((j, v, exact, block, *supported(q[::-1], cand, v)[:2]))
                metrics = [int(any(h[n] for h in hits)) for n in range(2, 6)]
                yield [k, fields[k][0]["cisi"], site, " ".join(q), observed, cand, medium,
                       len({v for v, _ in pool}), *metrics, int(bool(pairs)), len(pairs)], hits


def allocations(query, results):
    """Account for the same split of the nine marks in each medium, including ties."""
    gold = {k for k, (_, _, code) in query.items() if code == "520"}
    for group, key in [("all", lambda k: 1), ("length", lambda k: len(query[k][0])),
                       ("site", lambda k: query[k][1])]:
        choices = [set(z) for z in combinations(query, len(gold))
                   if Counter(map(key, z)) == Counter(map(key, gold))]
        for m in MEDIA:
            for col, metric in [(8, "whole"), (9, "block"), (12, "neighbour"), (13, "distinct_sum")]:
                values = {(r[0], r[5]): r[col] for r, _ in results if r[6] == m}

                def score(arrows):
                    return sum(values[k, "520" if k in arrows else "390"] for k in query)

                scores = [score(z) for z in choices]
                obs = score(gold)
                yield [group, m, metric, obs, len(scores), round(sum(scores) / len(scores), 3),
                       sum(x == obs for x in scores), sum(x >= obs for x in scores)]


def animals(base, fields):
    """Count a seal with several complete fields just once per sign."""
    seals = defaultdict(set)
    for q, k, s, m, _ in base:
        if m == "SEAL":
            seals[k].add(q)
    for unit in ("object", "design"):
        tags = {}
        for k, seqs in seals.items():
            row = fields[k][0]
            animal = row["symbol"].split(":")[0]
            key = k if unit == "object" else tuple(sorted(seqs))
            if key not in tags:
                tags[key] = [set(), set(), set(), set()]
            a, signs, locations, lengths = tags[key]
            a.add(animal)
            locations.add(row["site"])
            lengths.add(tuple(sorted(map(len, seqs))))
            signs.update(x for q in seqs for x in q)
        for cand in CHOICES:
            for animal in sorted({a for kinds, *_ in tags.values() for a in kinds}):
                # In the collapsed analysis, presence on any duplicate is enough.
                den = sum(cand in signs for _, signs, *_ in tags.values())
                n = sum(animal in kinds for kinds, *_ in tags.values())
                joint = sum(animal in kinds and cand in signs for kinds, signs, *_ in tags.values())
                # Match site and lengths on objects. Multi-site designs have no single stratum.
                expected = ""
                if unit == "object":
                    strata = defaultdict(list)
                    for kinds, signs, sites, lengths in tags.values():
                        strata[next(iter(sites)), next(iter(lengths))].append((animal in kinds, cand in signs))
                    expected = round(sum(sum(a for a, _ in g) * sum(b for _, b in g) / len(g)
                                         for g in strata.values()), 4)
                yield [unit, cand, animal, len(tags), den, n, joint, expected]


def total(tail):
    """Post hoc sensitivity only. No folding of long strokes, or arbitrary consecutive signs."""
    if tail == ("003", "003"):
        return 6
    if len(tail) == 1 and re.fullmatch("00[1-9]|01[2-9]", tail[0]):
        return int(tail[0][-1])
    return None


def ticks(base, fields, query):
    for q, k, site, medium, grade in base:
        for prefix in [("390",), ("520",), ("520", "220")]:
            n = total(q[len(prefix):])
            if q[:len(prefix)] == prefix and n:
                yield [k, fields[k][0]["cisi"], site, medium, fields[k][0]["symbol"], grade,
                       " ".join(q), " ".join(prefix), n, int(k in query)]


def completions(query, base):
    """Which code could restore the entire block, if *any* sign may be inserted?"""
    for k, (q, site, sign) in query.items():
        for medium in MEDIA:
            for row in dict.fromkeys([q, q[::-1]]):
                possibilities = defaultdict(set)
                size = len(q) + 1
                for v, _, s, m, _ in base:
                    if s == site or m != medium:
                        continue
                    for start in range(len(v) - size + 1):
                        window = v[start:start + size]
                        for i, x in enumerate(window):
                            if window[:i] + window[i+1:] == row:
                                possibilities[x].add(v)
                yield [k, medium, " ".join(row), sign, int(sign in possibilities), len(possibilities),
                       " | ".join(x + " (" + str(len(v)) + ")" for x, v in sorted(possibilities.items()))]


def neighbours(base, queries, fields):
    """Each matching tablet design appears once per query, candidate and ordered pair."""
    for k, (row, site, mark) in queries.items():
        for cand in CHOICES:
            pairs = {(x, cand) for x in row} | {(cand, x) for x in row}
            links = defaultdict(set)
            for v, j, s, m, _ in base:
                if m != "TAB" or site == s:
                    continue
                for i in range(len(v) - 1):
                    pair = v[i:i+2]
                    if pair in pairs:
                        links[pair, v].add(j)
            for (pair, v), keys in sorted(links.items()):
                yield [k, mark, cand, " ".join(pair), " ".join(v), " ".join(map(str, sorted(keys))),
                       " ".join(fields[j][0]["cisi"] for j in sorted(keys))]


def layouts(rows, fields):
    """Compare complete fields ending in single-row and stacked ticks, holding all earlier signs fixed."""
    cells = defaultdict(list)
    for v, k, site, m, grade in rows:
        if len(v) < 2 or not re.fullmatch("00[2-9]|01[2-9]", v[-1]):
            continue
        prefix, count = v[:-1], int(v[-1][-1])
        cells[prefix, count, v[-1][1]].append((k, site, m, grade))
    for (prefix, count, form), targets in sorted(cells.items()):
        peers = cells.get((prefix, count, "1" if form == "0" else "0"), [])
        for k, site, m, grade in targets:
            yield [" ".join(prefix), count, "stacked" if form == "1" else "single", k, fields[k][0]["cisi"],
                   m, site, grade, " ".join(str(j) for j, *_ in peers),
                   " ".join(str(j) for j, s, *_ in peers if s != site)]


def rivals(base, queries):
    """Post hoc. Test all possible first signs before short strokes, with 003 003 as a separate choice."""
    for k, (row, site, mark) in queries.items():
        count = total(row)
        if count is None:
            continue
        for mode in ("codes", "same_total"):
            for medium in MEDIA:
                for quality in ("all", "fair_plus"):
                    pool = defaultdict(set)
                    for v, j, s, m, grade in base:
                        if s == site or m != medium or (quality == "fair_plus" and grade not in GOOD):
                            continue
                        if (v[1:] == row if mode == "codes" else total(v[1:]) == count):
                            pool[v[0]].add(j)
                    yield [k, mark, count, mode, medium, quality, len(pool), len(pool.get(mark, [])),
                           " | ".join(a + " = " + " ".join(map(str, sorted(pool[a]))) for a in sorted(pool))]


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

    excluded = dict(separate(fields, cat))
    q = query_set(fields, cat, clean, excluded)
    assert Counter(x[2] for x in q.values()) == {"390": 5, "520": 4}
    base = [r for r in clean if r[1] not in excluded and r[3] in MEDIA]
    table("marks", "key site object id_no excavation animal_cat animal_export cult_cat cult_object cult_export "
          "cat_text export_text grade area section house room notes tested", ledger(fields, cat, excluded, q))
    results = list(compare(q, base, fields))
    table("tests", "key object site row observed candidate medium pool_designs whole block "
          "whole_reversed block_reversed neighbour neighbour_designs", (r for r, _ in results))
    table("links", "key candidate medium target object field whole block whole_reversed block_reversed",
          ([r[0], r[5], r[6], j, fields[j][0]["cisi"], " ".join(v), *map(int, flags)]
           for r, hits in results for j, v, *flags in hits))
    table("allocation", "fixed medium metric observed trials mean tied at_least", allocations(q, results))
    table("motifs", "unit sign animal total with_sign with_animal both expected_site_lengths", animals(base, fields))
    table("options", "key medium row mark found candidates signs_with_design_counts", completions(q, base))
    added = [((mark,) + row, k, s, "SEAL", fields[k][0]["condition"]) for k, (row, s, mark) in q.items()]
    table("strokes", "key object site medium animal grade field prefix ticks reconstructed",
          ticks(base + added, fields, q))
    table("neighbours", "key observed candidate pair tablet_field keys objects", neighbours(base, q, fields))
    table("layouts", "prefix total layout key object medium site grade other_layout other_site",
          layouts(base, fields))
    table("rivals", "key mark ticks mode medium quality candidates mark_hits alternatives", rivals(base, q))
    print("Checked ten tables for Study 112.")


if __name__ == "__main__":
    main()
