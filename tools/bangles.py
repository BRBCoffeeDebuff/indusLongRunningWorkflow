"""Study 102. Check physical measurements, sign transfers and positional alternatives."""
import argparse
import csv
import io
import re
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from boundaries import read
from recount import STUDIES, contains

OUT = STUDIES / "102-bangles"
DIMS = ("inner_mm", "outer_mm", "width_mm", "height_mm")
GROUPS = {"790": 1, "840": 2}
TALL = {f"03{i}": i for i in range(1, 6)}
SHORT = {f"00{i}": i for i in range(1, 6)}


def measurements(fields, catalog):
    """Use the register for names. Keep conflicting export associations visible."""
    with (OUT / "survey.csv").open(encoding="utf-8") as file:
        survey = {int(row["field"]): row for row in csv.DictReader(file)}
    assert set(survey) == set(range(612, 630)) | {2966}
    assert {r["cisi"] for r in survey.values()} == {f"M-{i}" for i in range(1628, 1647)}
    matches = []
    for number, row in survey.items():
        key, = (k for k, rows in fields.items() if rows[0]["cisi"] == row["cisi"])
        record = fields[key][0]
        a = catalog.get(key, {})
        same_id = record["excavation-idno"].endswith(f"83-{number}")
        assert same_id == (number != 615)
        reason = {615: "field conflict", 621: "caption conflict", 628: "caption conflict"}.get(number, "")
        matches.append([number, row["cisi"], key, record["excavation-idno"],
                        a.get("excavation", ""), a.get("id_no", ""),
                        " | ".join(r["text"] for r in fields[key]), reason])
    pairs = []
    for a, b in combinations(sorted(survey), 2):
        ra, rb = survey[a], survey[b]
        same = int(ra["grid"] == rb["grid"]) if ra["grid"] and rb["grid"] else ""
        ga, gb = (r["franke_groups"].split() for r in (ra, rb))
        diffs = [abs(float(ra[d]) - float(rb[d])) if ra[d] and rb[d] else "" for d in DIMS]
        pairs.append([a, b, same, int(ga == gb), " ".join(sorted(set(ga) & set(gb))), *diffs])
    target, = (p for p in pairs if p[3])
    assert target[:2] == [616, 629]
    ranks = []
    for name, skip in [("all", set()), ("omit_red", {628}), ("omit_615_621_628", {615, 621, 628})]:
        for index, dim in enumerate(DIMS, 5):
            vals = [p[index] for p in pairs if skip.isdisjoint(p[:2]) and p[index] != ""]
            delta = target[index]
            ranks.append([name, dim, delta, len(vals), sum(v < delta for v in vals),
                          vals.count(delta), sum(v > delta for v in vals),
                          sum(v <= 1 for v in vals), sum(v <= 2 for v in vals)])
    return matches, pairs, ranks


def transfers(fields, clean):
    """A segment never crosses a field or a printed slash."""
    query = ["405 631", "405", "631", "920 130 511", "790", "840", "790 840", "840 790",
             "740 032 840", "740 840 013", "400 740 032 840", "400 740 840 013"]
    raw = [(tuple(re.findall(r"\d{3}", s)), k, rows[0]["type"].split(":")[0])
           for k, rows in fields.items() for r in rows for s in r["text"].split("/")]
    for text in query:
        q = tuple(text.split())
        for scope, keep in [("bangles", {"BNGL"}), ("tablets", {"TAB"}), ("seals", {"SEAL"}),
                            ("other", {d for _, _, d in raw} - {"BNGL", "TAB", "SEAL"})]:
            relevant = [(s, k) for s, k, _, d, _ in clean if d in keep and contains(s, q)]
            keys = {k for s, k in relevant}
            whole = sorted({k for s, k in relevant if s == q})
            inclusive = {k for s, k, d in raw if d in keep and contains(s, q)}
            yield [text, scope, len(inclusive), len(keys), len(set(s for s, k in relevant)),
                   len(whole), " ".join(map(str, whole))]


def neighbors(clean):
    """One row per distinct field, outline and adjacent stroke code within a scope."""
    rows, scores = [], []
    for scope in ("tablets", "rest", "all"):
        designs = defaultdict(set)
        for s, k, _, medium, _ in clean:
            if scope != "all" and (scope == "tablets") != (medium == "TAB"):
                continue
            for x, y in zip(s, s[1:]):
                for ring, stroke in [(x, y), (y, x)]:
                    if ring in GROUPS and stroke in TALL | SHORT | {"013": 3}:
                        designs[s, ring, stroke].add(k)
        for (s, ring, stroke), keys in sorted(designs.items()):
            rows.append([scope, " ".join(s), ring, stroke, " ".join(map(str, sorted(keys)))])
        for rule, pool in [("tall", TALL), ("plus_short", TALL | SHORT),
                           ("plus_stacked_three", TALL | SHORT | {"013": 3})]:
            for test in ("790", "840", "both"):
                items = [(s, r, pool[j]) for s, r, j in designs if j in pool and test in (r, "both")]
                scores.append([scope, rule, test, len(set(s for s, _, _ in items)), len(items),
                               sum(GROUPS[r] == n for _, r, n in items),
                               sum(n == 2 for _, r, n in items)])
    return rows, scores


def orders(clean):
    """All 740 triples including 032 or 013, with exact matches of the rest of the field."""
    rows, matches = [], []
    for scope in ("TAB", "SEAL", "all"):
        items = defaultdict(set)
        for s, k, _, medium, _ in clean:
            if scope not in ("all", medium):
                continue
            for i, x in enumerate(s[:-2]):
                if x != "740":
                    continue
                a, b = s[i+1:i+3]
                for side, stroke, other in [("before", a, b), ("after", b, a)]:
                    if stroke in ("032", "013"):
                        items[other, stroke, side, s[:i], s[i+3:]].add(k)
        for (other, stroke, side, left, right), keys in sorted(items.items()):
            group = (stroke, other) if side == "before" else (other, stroke)
            whole = left + ("740",) + group + right
            rows.append([scope, other, stroke, side, " ".join(whole), len(keys),
                         " ".join(map(str, sorted(keys)))])
            if (stroke, side) == ("032", "before"):
                alternate = items.get((other, "013", "after", left, right))
                if alternate:
                    matches.append([scope, " ".join(whole),
                                    " ".join(left + ("740", other, "013") + right),
                                    " ".join(map(str, sorted(keys))),
                                    " ".join(map(str, sorted(alternate)))])
    return rows, matches


def predict(clean):
    """One vote per distinct complete field with a known following position."""
    for text in ("840", "740 840", "400 740 840"):
        prefix = tuple(text.split())
        for scope in ("all", "TAB", "SEAL"):
            witnesses = defaultdict(set)
            for s, k, _, medium, _ in clean:
                if scope not in ("all", medium):
                    continue
                for i in range(len(s) - len(prefix)):
                    if s[i:i+len(prefix)] == prefix:
                        witnesses[s[i+len(prefix)], s].add(k)
            for (answer, s), keys in sorted(witnesses.items()):
                yield [text, scope, answer, " ".join(s), " ".join(map(str, sorted(keys)))]


def holdouts(clean):
    """Predict the follower on complete designs. Remove all copies of every held-site field."""
    sites = defaultdict(set)
    for s, _, site, *_ in clean:
        sites[site].add(s)
    head = ("740", "840")
    for site, held in sorted(sites.items()):
        targets = [(s, i) for s in sorted(held) for i in range(2, len(s)) if s[i-2:i] == head]
        if not targets:
            continue
        train = set.union(*sites.values()) - held
        for q in [("840",), head, ("400",) + head]:
            votes = Counter(s[i] for s in train for i in range(len(q), len(s))
                            if s[i-len(q):i] == q)
            best = sorted(k for k in votes if votes[k] == max(votes.values()))
            for s, i in targets:
                if i < len(q) or s[i-len(q):i] != q:
                    continue
                result = ("abstain" if len(best) != 1 else "hit" if best[0] == s[i] else "miss")
                yield [site, " ".join(s), i + 1, " ".join(q), sum(votes.values()),
                       votes["013"], max(votes.values(), default=0), " ".join(best), s[i], result]


def links(fields, catalog, clean):
    valid = {(k, "+" + "-".join(s) + "+") for s, k, *_ in clean}
    for key, entries in sorted(fields.items()):
        raw = [r["text"] for r in entries]
        if not any(re.search(r"740-(?:840|032-840|790-032)", t) for t in raw):
            continue
        m, c = entries[0], catalog.get(key, {})
        yield [key, m["cisi"], m["site"], m["type"], c.get("excavation", ""),
               c.get("id_no", ""), c.get("m77id", ""), " / ".join(raw),
               " ".join("Y" if (key, r) in valid else "N" for r in raw)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    fields, catalog, clean = read(args.data)
    ids, pairs, ranks = measurements(fields, catalog)
    rows, scores = neighbors(clean)
    order, frames = orders(clean)
    tables = [
        ("identities", "field cisi key csv_excavation js_excavation js_id csv_codes review", ids),
        ("differences", "first second same_grid same_group shared_groups " + " ".join(DIMS), pairs),
        ("ranks", "sample measure delta_mm comparisons closer tied farther within1mm within2mm", ranks),
        ("transfer", "query scope all_keys clean_keys designs whole_keys whole_ids", transfers(fields, clean)),
        ("neighbors", "scope field outline strokes keys", rows),
        ("scores", "scope rule outline designs comparisons outline_hits always_two_hits", scores),
        ("orders", "scope other strokes relative_to_other design n keys", order),
        ("frames", "scope first second first_keys second_keys", frames),
        ("holdouts", "site design position context training votes013 top_votes candidates actual result", holdouts(clean)),
        ("following", "context scope next design keys", predict(clean)),
        ("witnesses", "key label site carrier excavation secondary m77 raw screened", links(fields, catalog, clean)),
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
