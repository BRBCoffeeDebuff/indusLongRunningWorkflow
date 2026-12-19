"""Study 109. Link complete seal and tablet fields and check the panel detail."""
import argparse
import csv
import io
import re
from collections import Counter, defaultdict
from pathlib import Path

from boundaries import GOOD, read
from recount import STUDIES

ROOT = STUDIES / "109-grids"
MARKED = ("741", "742", "745")
BARS = ("001", "002", "003", "004", "031", "032", "033", "034")
CODES = re.compile(r"\d{3}")


def designs(fields, clean, medium, graded=False):
    index = defaultdict(set)
    for q, k, site, _, grade in clean:
        if site == "Harappa" and fields[k][0]["type"] == medium and (not graded or grade in GOOD):
            index[q].add(k)
    return index


def objects(fields, keys):
    return " ".join(f"{fields[k][0]['cisi']}({k})" for k in sorted(keys))


def edges(fields, seals, tablets):
    """Only one extra edge sign. Preserve both possibilities on repeats."""
    for q, keys in sorted(tablets.items()):
        if len(q) < 3:
            continue
        for side, base, extra in (("last", q[:-1], q[-1]), ("first", q[1:], q[0])):
            if base in seals:
                yield [" ".join(base), objects(fields, seals[base]), side, extra,
                       " ".join(q), objects(fields, keys)]


def candidates(fields, catalog, clean):
    valid = {(k, q) for q, k, *_ in clean}
    for k, rows in fields.items():
        for r in rows:
            for line, raw in enumerate(r["text"].split("/"), 1):
                q = tuple(CODES.findall(raw))
                if (k not in (1106, 1213, 1464) and "617-550" not in raw and
                        raw.strip("+][") != "617-142" and
                        not (r["type"].startswith("TAB:") and ({"745", "790"} & set(q)
                             or "752-482" in raw or "482-240" in raw))):
                    continue
                ok = raw == r["text"] and (k, q) in valid and r["complete"] == "Y"
                yield [k, r["id"], line, r["cisi"], r["site"], r["type"], r["condition"],
                       catalog.get(k, {}).get("excavation", ""), r["symbol"], r["cult"],
                       raw, int(ok), " | ".join(a["text"] for a in rows if a is not r)]


def partners(fields, clean):
    for graded in (False, True):
        rows = [(q[1], k) for q, k, _, medium, grade in clean
                if medium == "TAB" and len(q) == 2 and q[0] == "700" and (not graded or grade in GOOD)]
        for code, count in sorted(Counter(x for x, k in rows).items()):
            keys = {k for x, k in rows if x == code}
            yield [int(graded), code, count, len(rows), len(keys), objects(fields, keys)]


def context_index(fields, clean):
    """Separate complete designs from bracketed fragments, keeping known context only."""
    index = defaultdict(set)
    for q, k, *_ in clean:
        index[("complete", q, "+", "+")].add(k)
    for k, rows in fields.items():
        for r in rows:
            raw = r["text"]
            if "/" in raw or not re.fullmatch(r"[+\]]\d{3}(-\d{3})*[+\[]", raw):
                continue
            if raw.startswith("]") or raw.endswith("["):
                q = tuple(CODES.findall(raw))
                if not {"000", "999"}.intersection(q):
                    index[("fragment", q, raw[0], raw[-1])].add(k)
    return index


def exchanges(fields, index):
    """Require at least one unchanged sign. Never collapse opposite edges or break types."""
    for (scope, q, left, right), keys in sorted(index.items()):
        if len(q) < 2:
            continue
        for j, code in enumerate(q):
            if code not in MARKED:
                continue
            for kind, options in (("marked", MARKED), ("plain", ("740",)), ("bars", BARS),
                                  ("expanded", BARS)):
                for option in options:
                    if kind == "marked" and option <= code:
                        continue
                    versions = ((option,),) if kind != "expanded" else (("740", option), (option, "740"))
                    for new in versions:
                        other = q[:j] + new + q[j+1:]
                        target = (scope, other, left, right)
                        if target in index:
                            context = q[:j] + ("_",) + q[j+1:]
                            yield [scope, left + "-".join(context) + right, code, kind,
                                   " ".join(new), objects(fields, keys), objects(fields, index[target])]


def opposite(fields, clean):
    for q, k, _, medium, grade in clean:
        if medium != "TAB" or len(q) != 2 or q[0] != "700" or not "031" <= q[1] <= "039":
            continue
        for r in fields[k]:
            for code in CODES.findall(r["text"]):
                if code in MARKED:
                    inner = MARKED.index(code) + 1
                    yield [k, r["cisi"], grade, r["id"], r["text"], code, inner, q[1],
                           int(q[1]) - 30, int(int(q[1]) - 30 == inner)]


def lengths(panel, bar, error):
    """Allow adverse movement of both ends of each measured span."""
    margin = 2 * error
    if min(panel, bar) <= margin:
        raise ValueError("Measurement too short")
    return (bar - margin) / (panel + margin), (bar + margin) / (panel - margin)


def measurements(fields):
    with (ROOT / "landmarks.csv").open() as source:
        for r in csv.DictReader(source):
            meta = fields[int(r["key"])][0]
            if meta["cisi"] != r["object"] or not meta["text"].startswith("+617-550-"):
                raise ValueError("Object mismatch")
            cells = [int(r["columns_" + side]) * int(r["rows_" + side]) for side in ("left", "right")]
            panel = int(r["panel_base"]) - int(r["panel_top"])
            bar = int(r["stroke_base"]) - int(r["stroke_top"])
            for error in (0, 1, 2):
                lo, hi = lengths(panel, bar, error)
                yield [r["object"], meta["text"], *cells, panel, bar, error,
                       f"{bar/panel:.3f}", f"{lo:.3f}", f"{hi:.3f}"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    fields, catalog, clean = read(args.data)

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

    links = []
    for graded in (False, True):
        seals, tablets = (designs(fields, clean, m, graded) for m in ("SEAL:S", "TAB:B"))
        for row in edges(fields, seals, tablets):
            links.append([int(graded), len(seals), len(tablets), *row])
    table("links", "graded seal_designs tablet_designs base seals edge extra long tablets", links)
    table("evidence", "key field line object site medium grade field_number symbol device raw screened other_fields",
          candidates(fields, catalog, clean))
    table("partners", "graded code fields total keys objects", partners(fields, clean))
    table("exchanges", "scope context code comparison substitute objects parallels",
          exchanges(fields, context_index(fields, clean)))
    table("opposite", "key object grade field raw code internal bars strokes equal", opposite(fields, clean))
    table("measurements", "object raw left_cells right_cells grid_height bar_height error ratio minimum maximum",
          measurements(fields))
    print("Checked six tables for Study 109.")


if __name__ == "__main__":
    main()
