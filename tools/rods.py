"""Study 103. Compare rod patterns, other faces and graphic groups with animal motifs."""
import argparse
import csv
import io
import re
from collections import defaultdict
from itertools import product
from pathlib import Path

from boundaries import read
from recount import STUDIES

OUT = STUDIES / "103-rods"
OVALS = {"803", "832", "838"}
BRACKETS = {"942", "943"}
UNKNOWN = {"000", "999"}
MD = "Mohenjo-daro"


def tokens(text):
    return tuple(re.findall(r"\d{3}", text))


def join(items):
    return " ".join(map(str, sorted(set(items))))


def fits(known, candidate, combine=False):
    return len(known) == len(candidate) and all(
        x in UNKNOWN or x == y or (combine and {x, y} <= OVALS)
        for x, y in zip(known, candidate)
    )


def variants(q, trim):
    # Each unresolved edge may stand for one sign or for no sign.
    left = (0, 1) if trim and q[0] == "000" else (0,)
    right = (0, 1) if trim and q[-1] == "000" else (0,)
    return [q[a:len(q) - b] for a, b in product(left, right)]


def frames(fields, clean):
    clean_rows = {(k, q) for q, k, *_ in clean}
    data, records = [], set()
    for mode in ["screened", "closed", "all"]:
        subset = []
        for k, rows in fields.items():
            for r in rows:
                q = tokens(r["text"])
                if len(q) != 5 or "/" in r["text"]:
                    continue
                if mode == "screened" and (k, q) not in clean_rows:
                    continue
                if mode == "closed" and not re.fullmatch(r"\+\d{3}(-\d{3})*\+", r["text"]):
                    continue
                definite = q[:2] == ("400", "740") and q[-1] == "240"
                possible = fits((q[0], q[1], q[4]), ("400", "740", "240"))
                if possible or r["type"] == "ROD":
                    records.add(k)
                subset.append((r["site"], r["type"].split(":")[0], q, definite, possible, k))
        for place in ("all", MD):
            for kind in ("ROD", "TAB", "SEAL", "nonrod"):
                pool = [r for r in subset if (place == "all" or place == r[0])
                        and (r[1] != "ROD" if kind == "nonrod" else r[1] == kind)]
                hit, allowed = ([r for r in pool if r[j]] for j in [3, 4])
                sizes = [v for group in (pool, hit, allowed)
                         for v in (len(group), len({r[2] for r in group}))]
                data.append([mode, place, kind, *sizes, join(r[5] for r in allowed)])
    return data, records


def completions(fields, clean):
    obs = defaultdict(list)
    for q, k, *_ in clean:
        obs[k].append(q)
    for target in [2967, 2968]:
        a, b = (tokens(r["text"]) for r in fields[target])
        for trim, combine in product([False, True], repeat=2):
            answers = defaultdict(set)
            for k, lines in obs.items():
                for i, line in enumerate(lines):
                    first = any(fits(v, line, combine) for v in variants(a, trim))
                    second = any(fits(v, line) for v in variants(b, trim))
                    if first:
                        answers["rod_face", line].add(k)
                        if any(i != j and any(fits(v, mate) for v in variants(b, trim))
                               for j, mate in enumerate(lines)):
                            answers["both", line].add(k)
                    if second:
                        answers["other_face", line].add(k)
            for mode in ("rod_face", "other_face", "both"):
                hits = [(line, keys) for (m, line), keys in sorted(answers.items()) if mode == m]
                for line, keys in hits or [((), set())]:
                    yield [target, "trim" if trim else "fixed", "pooled" if combine else "distinct",
                           mode, len(hits), " ".join(line), join(keys)]


def predict(candidates, index, actual):
    values = {line[index] for line in candidates}
    if len(values) != 1:
        return "ambiguous" if values else "absent"
    return "hit" if actual in values else "miss"


def damage(fields, clean):
    # An example is one distinct ordered pair. Remove its entire unordered
    # pair family, including every copy with the opposite field order.
    by_key = defaultdict(list)
    for q, k, *_ in clean:
        by_key[k].append(q)
    pairs = {tuple(sorted(lines)) for k, lines in by_key.items()
             if fields[k][0]["type"] == "TAB:B" and len(lines) == len(fields[k]) == 2}
    for target, mate in sorted({v for a, b in pairs for v in [(a, b), (b, a)]}):
        n = len(target)
        if n < 4:
            continue
        query = tuple(sorted([target, mate]))
        training = {(x, y) for pair in pairs - {query} for x, y in (pair, pair[::-1])}
        for mask, hidden in [("first_penultimate", {0, n - 2}), ("both_ends", {0, n - 1})]:
            q = tuple("000" if i in hidden else x for i, x in enumerate(target))
            any_field = {x for x, y in training if fits(q, x)}
            linked = {x for x, y in training if y == mate and fits(q, x)}
            with_mate = {x for x, y in training if y == mate}
            # The true field with this exact mate was excluded by design.
            assert target not in linked and linked <= any_field
            # Does agreement at a SINGLE lost position transfer even
            # where the whole line is new? A wrong line can be useful.
            results = [predict(pool, pos, target[pos]) for pool in (any_field, linked)
                       for pos in sorted(hidden)]
            yield [" ".join(target), " ".join(mate), n, mask, " ".join(q), len(any_field),
                   int(target in any_field), len(with_mate), len(linked), *results,
                   " | ".join(" ".join(t) for t in sorted(linked))]


def motif_tests(fields, catalog, clean):
    near, motif, controls = {2518}, [], []  # Add the disputed text 1604 to the audit, leave source codes intact.
    groups = defaultdict(set)
    for k, rows in fields.items():
        meta = rows[0]
        seqs = [tokens(r["text"]) for r in rows]
        tag = meta["symbol"]
        js = catalog.get(k, {}).get("symbol", "")
        if "Rhin" in (tag, js) or any((BRACKETS | {"940", "941"}).intersection(t) for t in seqs):
            near.add(k)
        for label, codes in [("942", {"942"}), ("942+943", BRACKETS), ("940", {"940"})]:
            for scope in ("all", "TAB:B", "TAB:C", "SEAL:S"):
                if scope != "all" and meta["type"] != scope:
                    continue
                hits = [t for t in seqs if codes.intersection(t)]
                bucket = "long" if any(len(t) > 1 for t in hits) else "isolated" if hits else "absent"
                groups[label, scope, bucket].add(k)
    for (label, scope, bucket), keys in sorted(groups.items()):
        in_cat = {k for k in keys if fields[k][0]["symbol"] == "Rhin"}
        no_tag = {k for k in keys if fields[k][0]["symbol"] in ("-", "", "None")}
        designs = {tokens(r["text"]) for k in keys for r in fields[k]
                   if bucket != "absent" and set(label.split("+")).intersection(tokens(r["text"]))}
        motif.append([label, scope, bucket, len(keys), len(designs) if designs else "",
                      len(in_cat), len(keys - in_cat - no_tag), len(no_tag), join(in_cat)])
    # Keep only objects whose entire screened inventory is one repeated
    # graphic (one or more fields). Report generic labels separately.
    by_key = defaultdict(list)
    for q, k, *_ in clean:
        by_key[k].append(q)
    designs = defaultdict(set)
    for k, lines in by_key.items():
        r = fields[k][0]
        if (r["type"] == "TAB:B" and len(lines) == len(fields[k])
                and len(set(lines)) == len(lines[0]) == 1 and r["symbol"] not in ("-", "", "None")):
            designs[lines[0][0]].add(k)
    for code, keys in sorted(designs.items()):
        labels = {fields[k][0]["symbol"] for k in keys}
        sites = {fields[k][0]["site"] for k in keys}
        controls.append([code, len(keys), len(sites), join(sites), len(labels), join(labels), join(keys)])
    return near, motif, controls


def crosswalk(fields, catalog):
    """Test hand-checked plate/text identities without overwriting either export."""
    with (OUT / "sources.csv").open(encoding="utf-8") as f:
        tags = {r["id"] for r in csv.DictReader(f)}
    with (OUT / "editions.csv").open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            k = int(row["key"])
            j = catalog[k]
            if (j["m77id"] != row["m77"] or fields[k][0]["cisi"] != row["cisi"]
                    or row["find"].replace(" ", "") != j["excavation"].replace(" ", "")
                    or not set(row["source_ids"].split()) <= tags):
                raise ValueError("Check plate references for " + row["cisi"])
            digital = [tokens(r["text"]) for r in fields[k]]
            hits = [t for t in digital if BRACKETS.intersection(t)]
            place = "embedded" if any(len(t) > 1 for t in hits) else "isolated" if hits else "absent"
            yield [row["cisi"], row["m77"], row["group_in_print"], place,
                   fields[k][0]["symbol"], row["animal_report"]]


def links(keys, fields, catalog):
    for k in sorted(keys):
        r = fields[k][0]
        j = catalog.get(k, {})
        yield [k, r["cisi"], r["site"], r["type"], r["material"], r["condition"],
               r["excavation-idno"], j.get("excavation"), j.get("m77id"), r["symbol"],
               j.get("symbol"), " ".join(x["text"] for x in fields[k]), j.get("text_code")]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    fields, catalog, clean = read(args.data)
    frame, keys = frames(fields, clean)
    near, counts, control = motif_tests(fields, catalog, clean)
    matches = list(completions(fields, clean))
    keys.update(int(k) for row in matches for k in row[-1].split())
    keys.update(int(k) for row in control for k in row[-1].split())
    tables = [
        ("crosswalk", "cisi m77 print_group csv_group csv_motif report", crosswalk(fields, catalog)),
        ("frames", "sample site carrier fields forms exact forms_exact possible forms_possible keys", frame),
        ("matches", "target edges ovals require options field keys", matches),
        ("damage", "target mate n mask visible options target_available mate_options linked_options "
         "first second_gap linked_first linked_second_gap linked", damage(fields, clean)),
        ("motifs", "codes scope placement keys forms rhino other_label no_label rhino_keys", counts),
        ("controls", "sign keys sites places labels symbols records", control),
        ("witnesses", "key label site carrier material condition field js_field m77 symbol js_symbol csv_text js_text",
         links(keys | near, fields, catalog)),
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
