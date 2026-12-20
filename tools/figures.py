"""Study 145. Do four human compounds share the contexts of their components?"""
import argparse
import csv
import io
from collections import Counter, defaultdict
from itertools import permutations
from pathlib import Path

from boundaries import GOOD, STUDIES, read
from harappa import paired

OUT = STUDIES / "145-figures"
BASES = ("892", "415", "550", "700")
FORMS = {"exact": ("125", "130", "122", "111"),
         "grouped": ("125 126", "130", "122", "111 110 116")}
ORDERS = tuple(permutations(range(4)))
# Flanks and quality sensitivity were added after seeing the full-line results.
VIEWS = ("line", "neighbors", "flank")
CASES = (2301, 4045, 4034, 2687, 2897, 1108, 552, 553, 1758, 3454, 662, 542, 4258,
         1272, 1362, 1366, 1818, 1820, 481, 1774, 1021, 1740, 1706, 1775, 3145,
         1250, 1692, 2544, 3483, 1271, 498, 1880, 2254, 60, 1149)


def neighbors(seq, i):
    return seq[i-1] if i else "^", seq[i+1] if i+1 < len(seq) else "$"


def exclude(seq, i):
    left, right = neighbors(seq, i)
    return (left in {"354", "390", "617"} or right in {"632", "810", "035"}
            or (len(seq) == 2 and 31 <= int(seq[1-i]) <= 39))


def contexts(seq, i, view):
    if view == "line":
        yield seq[:i] + ("_",) + seq[i+1:]
    elif view == "neighbors":
        a, b = neighbors(seq, i)
        yield a, "_", b
    elif view == "flank":
        if i >= 2:
            yield seq[i-2:i] + ("_",)
        if i+2 < len(seq):
            yield ("_",) + seq[i+1:i+3]
    else:
        raise ValueError(view)


def index(clean, view, omit=False):
    frames = defaultdict(lambda: defaultdict(set))
    for seq, key, *_ in clean:
        if len(seq) < 2:
            continue
        for i, code in enumerate(seq):
            if omit and exclude(seq, i):
                continue
            for frame in contexts(seq, i, view):
                frames[code][frame].add(key)
    return frames


def keys(nums):
    return " ".join(map(str, sorted(set(nums))))


def evaluate(clean):
    cells, examples, totals = [], [], []
    for view in VIEWS:
        for selection in ("all", "filtered", "fair+"):
            subset = (r for r in clean if selection != "fair+" or r[4] in GOOD)
            frames = index(subset, view, selection == "filtered")
            for scope, groups in FORMS.items():
                tags = [scope, view, selection]
                matrix = []
                for idx, group in enumerate(groups):
                    fs = defaultdict(set)
                    for form in group.split():
                        for frame, objects in frames[form].items():
                            fs[frame].update(objects)
                    row = []
                    for j, base in enumerate(BASES):
                        overlap = sorted(fs.keys() & frames[base].keys())
                        row.append(len(overlap))
                        cells.append(tags + [group, base, int(idx == j), len(fs), len(frames[base]), len(overlap)])
                        for frame in overlap:
                            examples.append(tags + [group, base, int(idx == j), " ".join(frame),
                                                    keys(fs[frame]), keys(frames[base][frame])])
                    matrix.append(row)
                for metric in ("contexts", "families"):
                    values = [sum(n if metric == "contexts" else int(n > 0)
                                  for n in (matrix[i][j] for i, j in enumerate(p))) for p in ORDERS]
                    totals.append(tags + [metric, values[0], sum(v >= values[0] for v in values),
                                          len(values), max(values)])
    return {"matrix": ("figures view selection forms base proposed figure_frames base_frames shared", cells),
            "witnesses": ("figures view selection forms base proposed context figure_keys base_keys", examples),
            "scores": ("figures view selection metric observed at_least assignments maximum", totals)}


def endings(clean):
    for sample in ("all", "fair+"):
        for tail in (("002",), ("003", "002")):
            seqs = defaultdict(set)
            for t, k, site, medium, condition in clean:
                if sample == "fair+" and condition not in GOOD:
                    continue
                if t[-len(tail)-1:-1] == tail:
                    seqs[t].add(k)
            counts = Counter(t[-1] for t in seqs)
            for end, n in counts.most_common():
                hits = [s for s in seqs if s[-1] == end]
                yield [sample, " ".join(tail), end, n, len(seqs), keys(k for s in hits for k in seqs[s])]


def controls(fields, clean):
    group = paired(fields, clean)
    for name, keep in [
        ("all", lambda t: True),
        ("400 740", lambda t: t[:2] == ("400", "740")),
        ("400 740 335", lambda t: t[:3] == ("400", "740", "335")),
        ("400 740 335-337", lambda t: t[:2] == ("400", "740") and t[2:3] in
         {("335",), ("336",), ("337",)})]:
        matches = [(k, t, n) for k, _, _, _, t, n, _ in group if keep(t)]
        designs = {(t, n) for k, t, n in matches}
        yield [name, len(matches), len(designs), sum(n == 2 for t, n in designs),
               keys(k for k, _, _ in matches)]


def objects(f, cat):
    with (STUDIES / "110-panels/copies.csv").open(encoding="utf-8") as file:
        panels = {r["object"]: r["left"] + "/" + r["right"]
                  for r in csv.DictReader(file) if r["scope"] == "measured"}
    for k in CASES:
        m, a = cat[k], f[k][0]
        yield [k, a["cisi"], m["site"], m["excavation"], m["id_no"], m["m77id"],
               a["type"], m["type"], a["condition"], m["material"], m["area"], m["house"],
               m["room"], m["depth"], panels.get(a["cisi"], ""), " | ".join(b["text"] for b in f[k])]


def tables(data):
    fields, catalog, clean = read(data)
    yield from evaluate(clean).items()
    yield "objects", ("key cisi site excavation number m77 field_type catalog_type grade material "
                      "area house room depth_ft cells_110 fields", objects(fields, catalog))
    yield "endings", ("grade preceding end designs total keys", endings(clean))
    yield "opposites", ("prefix records designs twos keys", controls(fields, clean))


def check(data, write=False):
    for name, (columns, records) in tables(data):
        out = io.StringIO()
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(columns.split())
        writer.writerows(records)
        b = out.getvalue().encode()
        path = OUT / (name + ".csv")
        if write:
            path.write_bytes(b)
        elif path.read_bytes() != b:
            raise ValueError(f"Review differences in {path}")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    cli.add_argument("--data", type=Path, default=Path("data"))
    args = cli.parse_args()
    check(args.data, args.write)
