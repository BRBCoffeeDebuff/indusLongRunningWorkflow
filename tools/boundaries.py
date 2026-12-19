"""Studies 95 and 96. Read both pinned files as data. Never execute downloaded JS."""
import argparse
import csv
import hashlib
import io
import json
import re
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

from recount import STUDIES, contains, load

TARGET = ("740", "690", "060", "550")
SERIES = {2322, 2382, 2978, 3725, 3726}
CYLINDER = {236, 1166}
BARS = ("320", "322", "323")
CHECK = BARS + ("318", "324", "325")
GOOD = {"Fair", "Good", "Fine"}
DEST = [STUDIES / "095-boundaries", STUDIES / "096-two-parts"]
CAT_SHA = "6650e21653c81374c104a3e07b2f20bb16a5059bd47beba2d5a4e186ccbfbc7c"


def read(folder):
    path = folder / "inscriptions.csv"
    reference = load(path)  # Requires the pinned checksum and expected counts.
    raw = (folder / "texts.js").read_bytes()
    if hashlib.sha256(raw).hexdigest() != CAT_SHA:
        raise ValueError("Unexpected texts.js checksum")
    obj = json.loads(raw.decode().split("=", 1)[1].strip().rstrip(";"))
    cat = {data[0]: dict(zip(obj["columns"], data, strict=True)) for data in obj["rows"]}
    fields = defaultdict(list)
    with path.open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            k = int(row["id"].split(".")[0])
            if k != 6000:
                fields[k].append(row)
    clean = []
    for k, rows in fields.items():
        meta = rows[0]
        for row in rows:
            t = row["text"]
            if row["complete"] == "Y" and re.fullmatch(r"\+\d{3}(-\d{3})*\+", t):
                seq = tuple(t[1:-1].split("-"))
                if {"000", "999"}.isdisjoint(seq):
                    clean.append((seq, k, meta["site"], meta["type"].split(":")[0], meta["condition"]))
    assert [(t, fields[k][0]["cisi"], *a) for t, k, *a in clean] == reference
    return fields, cat, clean


def sequences(rows):
    return {r[0] for r in rows}


def fields_by_sign(fields, clean):
    """An anywhere-on-different-fields check covers both directions and all edge pairs."""
    parts = {k: [tuple(re.findall(r"\d{3}", p)) for r in rows for p in r["text"].split("/")]
             for k, rows in fields.items()}
    d = sequences(clean)
    for code in CHECK:
        fwd = ("920", code)
        rev = fwd[::-1]
        across, isolated, within = [], [], []
        for k, segments in parts.items():
            if any("920" in a and code in b for i, a in enumerate(segments)
                   for j, b in enumerate(segments) if i != j):
                across.append(k)
            if any(t in (fwd, rev) for t in segments):
                isolated.append(k)
            if any(contains(t, fwd) for t in segments):
                within.append(k)
        yield [code, sum(code in t for t in d), sum(contains(t, fwd) for t in d),
               sum(contains(t, rev) for t in d), len(within), len(isolated), len(across),
               " ".join(map(str, isolated)), " ".join(map(str, across))]


def pools(clean):
    for name, choices in (("320", BARS[:1]), ("320_322_323", BARS),
                          ("add_318_324", CHECK[:5]), ("add_325", CHECK)):
        for desc, subset in (("all", clean), ("fair_or_better", [r for r in clean if r[-1] in GOOD]),
                             ("no_sherd", [r for r in clean if r[1] != 3815])):
            d = {tuple("B" if s in choices else s for s in t) for t, *_ in subset}
            selected = {t for t in d if "B" in t}
            hit = {t for t in selected if contains(t, ("920", "B"))}
            other = {t for t in selected if contains(t, ("900", "B"))}
            yield [name, desc, len(selected), len(hit), len(other), len(hit | other),
                   sum(t == ("920", "B") for t in selected)]


def objects(fields, cat, selected):
    for k in sorted(selected):
        rows = fields[k]
        m = rows[0]
        a = cat.get(k, {})
        if a and m["cisi"] != "-":
            assert a["cisi"].strip(" <>") in ("", m["cisi"]), k
        yield [k, m["cisi"], m["site"], m["type"], m["condition"], m["symbol"], m["dir."], m["area-section"],
               m["excavation-idno"], " | ".join(r["text"] for r in rows),
               a.get("excavation", ""), a.get("m77id", ""), a.get("text_code", ""),
               a.get("id_no", ""), a.get("reference", ""), a.get("material", ""),
               a.get("period", ""), a.get("block", "")]


def companions(fields):
    for k, rows in fields.items():
        seqs = [tuple(re.findall(r"\d{3}", p)) for r in rows for p in r["text"].split("/")]
        long = any(contains(t, TARGET) or contains(t, TARGET[::-1]) for t in seqs)
        short = any(len(t) == 2 and "690" in t and set(t).intersection(BARS) for t in seqs)
        if long or short:
            yield [k, rows[0]["cisi"], int(long), int(short), rows[0]["type"], rows[0]["material"],
                   " | ".join(r["text"] for r in rows)]


def samples(clean):
    base = [r for r in clean if r[1] not in SERIES | CYLINDER]
    yield "others", sequences(base)
    yield "four_only", {t for t, *_ in base if len(t) == 4}
    for c in ["TAB", "SEAL"]:
        yield c, {t for t, k, s, carrier, q in base if carrier == c}
    yield "elsewhere", {t for t, k, s, *_ in base if s != "Mohenjo-daro"}
    yield "fair_or_better", {t for t, k, s, c, q in base if q in GOOD}
    yield "elsewhere_fair", {t for t, k, s, c, q in base if s != "Mohenjo-daro" and q in GOOD}
    yield "outer_four", sequences(base)


def comparisons(clean):
    for group, pool in samples(clean):
        for i in (1, 2, 3):
            a, b = TARGET[:i], TARGET[i:]
            left = {t for t in pool if len(t) > len(a) and t[:i] == a}
            right = {t for t in pool if len(t) > len(b) and t[-len(b):] == b}
            if group == "outer_four":
                left = {t[:4] for t in left}
                right = {t[-4:] for t in right}
            yield [group, len(pool), i, " ".join(a), " ".join(b), len(left), len(right),
                   min(len(left), len(right)), int(a in pool), int(b in pool)]


def ranks(clean):
    pool = sequences([r for r in clean if r[1] not in CYLINDER])
    left = Counter(t[:2] for t in pool if len(t) > 2)
    right = Counter(t[-2:] for t in pool if len(t) > 2)
    rows = []
    for t in pool:
        if len(t) == 4:
            counts = (left[t[:2]] - 1, right[t[-2:]] - 1)
            rows.append([min(counts), " ".join(t), *counts, int(t == TARGET)])
    return sorted(rows, key=lambda x: (-x[0], x[1]))


def transitions(clean):
    for name, pool in samples(clean):
        if name == "outer_four":
            continue
        for a, b in zip(TARGET, TARGET[1:]):
            matches = {t for t in pool if contains(t, (a, b))}
            yield [name, a, b, len(matches), sum(t[:2] == (a, b) for t in matches),
                   sum(t[-2:] == (a, b) for t in matches),
                   sum(contains(t, (b, a)) for t in pool)]


def substitution(clean):
    for name, pool in samples(clean):
        if name == "outer_four":
            continue
        d = {t for t in pool if len(t) >= 3}
        a, b = ({t[:-2] for t in d if t[-2:] == (code, "550")} for code in ["060", "002"])
        yield [name, len(a), sum(t[-2] == "060" for t in d), len(b), sum(t[-2] == "002" for t in d),
               len(a & b), sum(t[-1] == "550" for t in d), len(d)]


def exchanges(clean):
    """A square needs all four distinct designs, each with two signs on each side."""
    edges = defaultdict(set)
    for t, k, *_ in clean:
        if len(t) == 4 and k not in CYLINDER:
            edges[t[:2], t[2:]].add(k)
    adj = defaultdict(set)
    for a, b in edges:
        adj[a].add(b)
    squares = Counter()
    for a, x in combinations(sorted(adj), 2):
        for b, y in combinations(sorted(adj[a] & adj[x]), 2):
            squares.update([(a, b), (x, b), (a, y), (x, y)])
    deg = Counter(b for a, b in edges)
    for (a, b), keys in sorted(edges.items()):
        yield [" ".join(a), " ".join(b), " ".join(map(str, sorted(keys))),
               len(adj[a]) - 1, deg[b] - 1, squares[a, b]]


def motifs(fields, clean):
    groups = defaultdict(set)
    for t, k, site, c, q in clean:
        if k in SERIES | CYLINDER or c != "SEAL":
            continue
        symbol = fields[k][0]["symbol"].split(":")[0]
        if symbol not in ("-", "", "None"):
            groups[site].add((k, t, symbol))
    for site, items in sorted(groups.items()):
        for pair in (TARGET[:2], TARGET[2:]):
            yes = Counter(m for k, t, m in items if contains(t, pair))
            no = Counter(m for k, t, m in items if not contains(t, pair))
            if yes:
                for m in sorted(yes):
                    yield [site, " ".join(pair), m, yes[m], sum(yes.values()), no[m], sum(no.values())]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    fields, cat, clean = read(args.data)
    bars = {k for k, rs in fields.items() if any(s in r["text"] for s in CHECK for r in rs)}
    pairs = set(zip(TARGET, TARGET[1:]))
    spellings = {"-".join(p) for a, b in pairs | {("002", "550")} for p in [(a, b), (b, a)]}
    linked = {k for k, rs in fields.items() if any(p in r["text"] for p in spellings for r in rs)}
    partners = list(companions(fields))
    graph = list(exchanges(clean))
    focus = {"390 003", "390 016"}
    linked.update(int(k) for a, b, keys, *_ in graph
                  if a in focus and b == "002 861" for k in keys.split())
    assert {r[0] for r in partners} == SERIES and all(r[2] == r[3] for r in partners)
    print(len(fields), "keys", sum(map(len, fields.values())), "rows",
          sum(len(v) > 1 for v in fields.values()), "multirow keys",
          sum(r["text"].count("/") for v in fields.values() for r in v), "slashes")
    head = "key label site type condition symbol direction area field_export all_fields field_catalog M77 single_catalog_text id_no reference material period block"
    tables = [
        (0, "boundaries", "sign designs left_920 right_920 raw_forward_keys isolated_keys split_keys isolated_ids split_ids", fields_by_sign(fields, clean)),
        (0, "mergers", "group subset designs left_920 left_900 either isolated", pools(clean)),
        (0, "companions", "key object long short type material fields", partners),
        (0, "objects", head, objects(fields, cat, bars | {4143})),
        (1, "objects", head, objects(fields, cat, linked | {3402})),
        (1, "cuts", "subset pool cut left right longer_left longer_right weaker exact_left exact_right", comparisons(clean)),
        (1, "ranking", "weaker design left right target", ranks(clean)),
        (1, "pairs", "subset first second designs left_edge right_edge reverse", transitions(clean)),
        (1, "alternatives", "subset end_060_550 penult_060 end_002_550 penult_002 shared end_550 designs", substitution(clean)),
        (1, "exchanges", "left right keys other_endings other_beginnings squares", graph),
        (1, "images", "site pair motif with_motif with_total other_motif other_total", motifs(fields, clean)),
    ]
    for index, name, header, rows in tables:
        out = io.StringIO()
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)
        path = DEST[index] / (name + ".csv")
        if args.write:
            path.write_text(out.getvalue(), encoding="utf-8")
        elif path.read_text(encoding="utf-8") != out.getvalue():
            raise ValueError(f"Mismatch in {path}")
        print("Wrote" if args.write else "Verified", name, out.getvalue().count("\n") - 1)


if __name__ == "__main__":
    main()
