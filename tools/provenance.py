"""Study 105. Compare complete lines before inferring loss on a worn tablet."""
import argparse
import csv
import io
import re
from collections import defaultdict
from pathlib import Path

from boundaries import GOOD, read
from recount import STUDIES

OUT = STUDIES / "105-provenance"
PAIR = ("400", "740")
START, NEXT = PAIR[:1], PAIR[1:]
HISTORICAL = {1208, 4413, 1612, 1613, 1614, 1615, 4490, 1254, 3697, 3643,
              730, 737, 2314, 2499, 1635, 1636, 494, 215}


def join(entries):
    return " ".join(str(x) for x in sorted(set(entries)))


def seq(q):
    return " ".join(q)


def good(r):
    return r["condition"] in GOOD and r["preservation"] == "complete" and r["dir."] == "R/L"


def cases(fields, data, strict):
    """An index of design -> keys and distinct clean companion fields per key."""
    strings, faces = defaultdict(set), defaultdict(set)
    for q, k, *_ in data:
        if strict and not good(fields[k][0]):
            continue
        faces[k].add(q)
        if "503" not in q:
            strings[q].add(k)
    return dict(strings), faces


def deletions(strings, screen):
    groups = defaultdict(list)
    for q in strings:
        if len(q) >= 3:
            groups[q[:2]].append(q[2:])
    for (a, b), tails in sorted(groups.items()):
        first = {t for t in tails if (b,) + t in strings}
        second = {t for t in tails if (a,) + t in strings}
        yield [screen, a, b, len(tails), len(first), len(second), len(first & second),
               len({t for t in tails if t in strings})]


def bins(q, keys, fields):
    yield ("length", "-", "-", len(q))
    for site, medium in sorted({(fields[k][0]["site"], fields[k][0]["type"]) for k in keys}):
        yield ("local", site, medium, len(q))


def controls(strings, fields, screen):
    # Use a set of tails so that a common ending counts once per match pool.
    pool = defaultdict(set)
    for q, keys in strings.items():
        if len(q) < 3 or q[:2] == PAIR:
            continue
        for loc in bins(q, keys, fields):
            pool[loc, "other"].add(q[2:])
            if q[1] == "740":
                pool[loc, "other_740"].add(q[2:])
    for q, keys in sorted(strings.items()):
        if len(q) < 3 or q[:2] != PAIR:
            continue
        for loc in bins(q, keys, fields):
            for label in ("other", "other_740"):
                # Never match an ending to itself, even after a different pair.
                alternatives = pool[loc, label] - {q[2:]}
                for omit, prefix in [("400", NEXT), ("740", START)]:
                    yield [screen, *loc, label, omit, seq(q[2:]), int(prefix + q[2:] in strings),
                           len(alternatives), sum(prefix + t in strings for t in alternatives)]


def totals(rows):
    scores = defaultdict(list)
    for screen, unit, _, _, _, label, omit, _, hit, n, m in rows:
        scores[screen, unit, label, omit].append((hit, n, m))
    for key, obs in sorted(scores.items()):
        matched = [(h, m/n) for h, n, m in obs if n]
        yield [*key, len(obs), len(matched), sum(h for h, _ in matched),
               round(sum(e for _, e in matched), 5)]


def exchange(fields, strings, screen):
    """Condition on the incidence of long and short forms of each distinct tail."""
    bins_by_pair = defaultdict(lambda: defaultdict(set))
    for q, keys in strings.items():
        if len(q) >= 3 and q[1] == "740":
            for loc in bins(q, keys, fields):
                bins_by_pair[loc][q[2:]].add(q[0] == "400")
    for loc, tails in sorted(bins_by_pair.items()):
        fixed = {t for t, labels in tails.items() if len(labels) == 2}
        target = {t for t, labels in tails.items() if labels == {True}}
        pool = set(tails) - fixed
        hits = {t for t in tails if NEXT + t in strings}
        n, take, yes = len(pool), len(target), len(pool & hits)
        if not take and not fixed:
            continue
        expected = take * yes / n if n else 0
        variable = int(0 < take < n and 0 < yes < n)
        yield [screen, *loc, len(fixed), len(fixed & hits), take, n-take, yes, variable,
               len(target & hits), round(expected, 7)]


def balance(groups):
    by_sample = defaultdict(list)
    for row in groups:
        by_sample[tuple(row[:2])].append(row)
    for sample, items in sorted(by_sample.items()):
        for scope, rows in [("every", items), ("variable", [r for r in items if r[10]])]:
            n = sum(r[5] + r[7] for r in rows)
            total = sum(r[6] + r[11] for r in rows)
            expected = sum(r[6] + r[12] for r in rows)
            yield [*sample, scope, len(rows), n, total, round(expected, 5)]


def animals(fields, cat, data, keep):
    # Hold out all four old Pakistan cases to ask what could be inferred from the rest.
    triangle_keys = {1612, 1613, 1614, 1615}
    for q, k, *_ in data:
        r = fields[k][0]
        if r["symbol"].split(":")[0] != "Gavi" or not r["type"].startswith("TAB:"):
            continue
        keep.add(k)
        reconstructed = "reconstruct" in cat.get(k, {}).get("notes", "").lower()
        yield [k, r["cisi"], r["site"], r["type"], seq(q), int(k in triangle_keys),
               int(good(r) and not reconstructed), int("503" in q), int("017" in q)]


def matches(fields, strings, screen, keep):
    """Enumerate every whole-field counterpart of any 400-initial design."""
    for q, keys in sorted(strings.items()):
        if len(q) < 3 or q[:1] != START or q[1:] not in strings:
            continue
        other = strings[q[1:]]
        keep.update(keys | other)
        def labels(ks, attr):
            return {fields[k][0][attr] for k in ks}
        def both(ks):
            return {(fields[k][0]["site"], fields[k][0]["type"]) for k in ks}
        shared = both(keys) & both(other)
        yield [screen, seq(q[1:]), join(keys), join(other), join(labels(keys, "cisi")),
               join(labels(other, "cisi")), join(labels(keys, "site") & labels(other, "site")),
               " | ".join(f"{s}/{m}" for s, m in sorted(shared))]


def local(fields, strings, faces, screen):
    for q, keys in sorted(strings.items()):
        if len(q) < 3 or q[:1] != START or q[1:] not in strings:
            continue
        long, short = defaultdict(set), defaultdict(set)
        for side, ks in [(long, keys), (short, strings[q[1:]])]:
            for k in ks:
                r = fields[k][0]
                if r["type"].split(":")[0] in {"TAB", "SEAL"}:
                    side[r["site"]].add(k)
        for site in sorted(long.keys() & short.keys()):
            row = [screen, seq(q[1:]), site]
            partners, animals = [], []
            for x, ks in [(q, long[site]), (q[1:], short[site])]:
                media = {fields[k][0]["type"].split(":")[0] for k in ks}
                paired = {y for k in ks for y in faces[k] if x != y}
                known = {fields[k][0]["symbol"].split(":")[0] for k in ks} - {"", "-", "None", "Mult"}
                row.extend([join(ks), join(media), join(known), " | ".join(map(seq, sorted(paired)))])
                partners.append(paired)
                animals.append(known)
            yield [*row, join(animals[0] & animals[1]),
                   " | ".join(map(seq, sorted(partners[0] & partners[1])))]


def triangle(fields, cat, data, keep):
    # Show partial fields and unresolved neighbors as well as readings called complete.
    clean = {(q, k) for q, k, *_ in data}
    for k, rows in sorted(fields.items()):
        r = rows[0]
        for field in rows:
            q = tuple(re.findall(r"\d{3}", field["text"]))
            is_target = bool(len(q) >= 3 and q[-1] == "503" and q[-3] == "740"
                             and q[:-3] in (START, ()))
            gharial = r["symbol"].split(":")[0] == "Gavi"
            if not (is_target or (gharial and "503" in q)):
                continue
            keep.add(k)
            note = cat.get(k, {}).get("notes", "")
            yield [k, r["cisi"], field["text"], r["symbol"], r["type"], int(is_target),
                   q[-2] if is_target else "", int((q, k) in clean), int(good(r)),
                   int("reconstruct" in note.lower()), note]


def records(fields, cat, keep):
    for k in sorted(keep):
        rows = fields.get(k, [])
        r = rows[0] if rows else {}
        j = cat.get(k, {})
        yield [k, r.get("cisi", ""), j.get("excavation"), j.get("id_no"), j.get("m77id"),
               j.get("site"), j.get("area"), j.get("house"), j.get("room"), j.get("depth"),
               j.get("type"), j.get("symbol"), j.get("cult"), j.get("material"),
               j.get("text_condition"), j.get("artefact_preservation"), j.get("direction"),
               " ".join(v["text"] for v in rows), j.get("text_code"), j.get("notes")]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    fields, cat, data = read(args.data)
    keep = set(HISTORICAL)
    groups = []
    paired, places, freq, checks = [], [], [], []
    for screen in ("all", "strict"):
        strings, faces = cases(fields, data, screen == "strict")
        groups.extend(exchange(fields, strings, screen))
        paired.extend(matches(fields, strings, screen, keep))
        places.extend(local(fields, strings, faces, screen))
        freq.extend(deletions(strings, screen))
        checks.extend(controls(strings, fields, screen))
    frames = list(triangle(fields, cat, data, keep))
    images = list(animals(fields, cat, data, keep))
    tables = [
        ("animals", "key cisi site type design withheld reliable triangle stacked_seven", images),
        ("exchange", "sample match site type length fixed fixed_hits comb other hits variable "
                     "observed_exclusive expected_exclusive", groups),
        ("balance", "sample match scope groups designs observed expected", balance(groups)),
        ("triangle", "key cisi field label type frame middle screened strict reconstructed notes", frames),
        ("deletion", "sample first second designs omit_first omit_second both_individually omit_both", freq),
        ("matches", "sample shorter long_keys short_keys long_labels short_labels common_sites site_and_type", paired),
        ("local", "sample shorter site long_keys long_type long_labels long_companions "
                  "short_keys short_type short_labels short_companions shared_label shared_companion", places),
        ("controls", "sample match site type length pool omit remainder hit controls hits", checks),
        ("expected", "sample match pool omit positions matched observed expected", totals(checks)),
        ("records", "key cisi excavation number m77 site area house room depth type label stand material "
                    "condition state direction csv_fields js_field notes", records(fields, cat, keep)),
    ]
    for name, header, rows in tables:
        buf = io.StringIO()
        w = csv.writer(buf, lineterminator="\n")
        w.writerow(header.split())
        w.writerows(rows)
        path = OUT / (name + ".csv")
        if args.write:
            path.write_text(buf.getvalue(), encoding="utf8")
        if buf.getvalue() != path.read_text(encoding="utf8"):
            raise ValueError("Check " + name)
        print("Verified", name)


if __name__ == "__main__":
    main()
