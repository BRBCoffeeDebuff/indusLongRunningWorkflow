"""Study 120. Tests of carrier counts, the column tablets and DK field numbers."""
import argparse
import csv
import io
import re
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

from boundaries import STUDIES, GOOD, read

OUT = STUDIES / "120-columns"
PANEL = {f"M-{n}" for n in (*range(457, 464), *range(1409, 1415), 540)}
CROSS = {f"M-{n}" for n in (*range(464, 468), 1415, 1416, 2026)}
FIGURES = {"151", "154", "156"}
DIRECTIONS = {"G. (N)": "N", "G. (S)": "S", "G.(S)": "S"}
PAIR = ("740", "630")


def label(v):
    return v["cisi"].strip("< ")


def field_number(v):
    m = re.fullmatch(r"DK([0-9]+)", v["excavation"])
    return int(m[1]) if m else None


def compare_objects(fields, cat):
    for k, v in cat.items():
        if label(v) in PANEL | CROSS or k in (5241, 5242, 3502, 3554, 3383):
            rr = fields.get(k, [])
            yield (k, label(v), v["excavation"], v["section"], v["block"], v["house"],
                   v["room"], v["phase"], v["depth"], v["material"], v["text_condition"],
                   " | ".join(r["text"] for r in rr), v["symbol"], rr[0]["symbol"] if rr else "")


def carrier_cases(clean, fields):
    groups = defaultdict(set)
    for q, k, _, medium, _ in clean:
        if medium == "TAB":
            groups[k].add(q)
    for k, lines in groups.items():
        for q in lines:
            if len(q) != 2 or "700" not in q:
                continue
            count = q[1 - q.index("700")]
            if not (1 <= int(count) <= 9 or 31 <= int(count) <= 39):
                continue
            for p in lines - {q}:
                for x in sorted(FIGURES.intersection(p)):
                    v = fields[k][0]
                    yield (k, v["cisi"], v["site"], v["type"], v["condition"], x,
                           " ".join(p), " ".join(q), count, int(count) % 10)


def counts(cases):
    for grade in ("all", "Fair+"):
        for x in ("151", "154", "156", "pooled", "without prism formula"):
            hits = [r for r in cases if (grade == "all" or r[4] in GOOD)
                    and (r[5] == x or x == "pooled" or
                         (x == "without prism formula" and r[6] not in {"154 003", "156 003"}))]
            for mode in ("keys", "combinations"):
                d = {((r[0], r[8]) if mode == "keys" else (r[6], r[8])): r[-1] for r in hits}
                freq = Counter(d.values())
                yield grade, x, mode, len(d), freq[2], freq[3], freq[4], len(d) - sum(freq[i] for i in (2,3,4))


def source_numbers(cat):
    values = defaultdict(set)
    for v in cat.values():
        if v["area"] != "DK" or label(v) in PANEL or not v["block"]:
            continue
        num = field_number(v)
        if num is not None and v["section"] in DIRECTIONS:
            values[num].add((DIRECTIONS[v["section"]], v["block"]))
    return values


def agreement(values):
    """A number appearing more than once has only one vote. Omit disputed labels."""
    return {k: next(iter(s)) for k, s in values.items() if len(s) == 1}


def nearest(n, pool, gap=0):
    return sorted((m for m in pool if abs(m - n) > gap), key=lambda m: (abs(m - n), m))[:5]


def guess(n, pool, gap=0):
    ids = nearest(n, pool, gap)
    sides = Counter(pool[m][0] for m in ids)
    majority, votes = sides.most_common(1)[0]
    unanimous = majority if votes == 5 else ""
    block = pool[ids[0]][1] if votes == 5 and len({pool[m] for m in ids}) == 1 else ""
    return majority, unanimous, block, " ".join(str(m) + pool[m][0] for m in ids)


def stable(n, pool):
    a, b = guess(n, pool), guess(n, pool, 50)
    return a[1] if a[1] == b[1] else ""


def calibration(pool):
    for gap in (0, 50, "both"):
        results = {}
        for n in pool:
            if gap == "both":
                side = stable(n, pool)
                results[n] = side, side, "", ""
            else:
                results[n] = guess(n, pool, gap)
        for lo, hi in ((0, 10000), (10000, 100000)):
            nn = [n for n in pool if lo <= n < hi]
            for method, col in enumerate(("majority", "unanimous", "same block")):
                if gap == "both" and method != 1:
                    continue
                for target in ("N", "S", "either"):
                    calls = [n for n in nn if results[n][method]
                             and (target == "either" or results[n][0] == target)]
                    correct = [n for n in calls if results[n][0] == pool[n][0]
                               and (method != 2 or results[n][2] == pool[n][1])]
                    yield (str(gap), lo, col, target, len(nn), len(calls), len(correct),
                           " ".join(map(str, sorted(set(calls) - set(correct)))))


def locations(cat, pool):
    for k, v in cat.items():
        if label(v) in PANEL:
            n = field_number(v)
            for test in ([n, 12338] if label(v) == "M-457" else [n]):
                for gap in (0, 50):
                    yield (k, label(v), test, gap, DIRECTIONS.get(v["section"], ""),
                           v["block"], *guess(test, pool, gap))


def contexts(clean, fields):
    for q, k, s, a, grade in clean:
        if any(pair == PAIR for pair in zip(q, q[1:])) or (
                a == "TAB" and s == "Mohenjo-daro" and q[0] == "740"):
            yield k, fields[k][0]["cisi"], s, fields[k][0]["type"], grade, " ".join(q)


def layout():
    with (OUT / "landmarks.csv").open() as f:
        for r in csv.DictReader(f):
            x, end, y, bottom, a, b = (int(r[col]) for col in
                ("left", "right", "upper", "lower", "frame_left", "frame_right"))
            w = end - x
            assert 0 <= x < a < b < end < int(r["width"]) and 0 <= y < bottom < int(r["height"])
            yield r["object"], (a-x)/w, (b-x)/w, (b-a)/w, w/(bottom-y)


def fit(points):
    """Predict two edge locations without using the target's frame measurements."""
    for name, a, b, width, ratio in points:
        others = [r for r in points if r[0] not in {"M-540", name}]
        left, right = [median(r[j] for r in others) for j in (1, 2)]
        yield (name, *(round(100 * z, 2) for z in (a, b, width, left, right,
                        max(abs(a-left), abs(b-right)))), round(ratio, 3))


def tables(fields, cat, clean):
    cases = list(carrier_cases(clean, fields))
    values = source_numbers(cat)
    pool = agreement(values)
    yield "objects", "key label field section block house room phase level_ft material grade lines cat_symbol csv_symbol", compare_objects(fields, cat)
    yield "carriers", "key label site type grade figure other_field count_field code value", cases
    yield "counts", "grade figure unit total two three four other", counts(cases)
    yield "contexts", "key label site type grade line", contexts(clean, fields)
    yield "layout", "label left_pct right_pct width_pct expected_left expected_right max_error_pct aspect", fit(list(layout()))
    yield "register", "DK section_block used", ((n, " | ".join(d+":"+b for d,b in sorted(value)), n in pool)
                                             for n, value in values.items())
    yield "calibration", "gap lower_bound rule prediction cases calls correct errors_DK", calibration(pool)
    yield "locations", "key label DK gap recorded_side recorded_block majority unanimous block nearest", locations(cat, pool)


def run(folder, write=False):
    for name, header, records in tables(*read(folder)):
        buf = io.StringIO()
        writer = csv.writer(buf, lineterminator="\n")
        writer.writerow(header.split())
        data = sorted(records)
        writer.writerows(data)
        f = OUT / (name + ".csv")
        if write:
            f.write_bytes(buf.getvalue().encode())
        if f.read_bytes() != buf.getvalue().encode():
            raise ValueError(f"Mismatch in {f}")
        print(name, len(data))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    run(args.folder, args.write)
