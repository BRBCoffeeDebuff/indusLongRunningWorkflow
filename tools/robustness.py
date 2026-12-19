"""Rebuild study 97. Look for identical sets of four designs under different cuts."""
import argparse
import csv
import io
from collections import defaultdict
from itertools import combinations
from pathlib import Path

from boundaries import CYLINDER, GOOD, SERIES, STUDIES, TARGET, read

OUT = STUDIES / "097-exchanges"
EXCLUSIONS = {
    "full": set(), "omit_H1893": {374}, "omit_136": {136}, "omit_4260": {4260},
    "omit_both_Dholavira": {136, 4260}, "omit_all_three": {374, 136, 4260}
}


def squares(designs, split):
    by_left = defaultdict(set)
    for t in designs:
        by_left[t[:split]].add(t[split:])
    for a, b in combinations(sorted(by_left), 2):
        for x, y in combinations(sorted(by_left[a] & by_left[b]), 2):
            yield (a+x, a+y, b+x, b+y)


def all_cuts(designs):
    cuts = defaultdict(list)
    for split in range(1, 4):
        for square in squares(designs, split):
            cuts[tuple(sorted(square))].append(split)
    return cuts


def dropouts(clean):
    for name, excluded in EXCLUSIONS.items():
        others = {t for t, k, *_ in clean if k not in excluded | CYLINDER | SERIES}
        four = {t for t in others if len(t) == 4} | {TARGET}
        sets = list(squares(four, 2))
        counts = []
        for i in (1, 2, 3):
            counts.extend((sum(len(t) > i and t[:i] == TARGET[:i] for t in others),
                           sum(len(t) > 4-i and t[i-4:] == TARGET[i:] for t in others)))
        yield [name, len(others), len(four), len(sets),
               sum(any(t[2:] == TARGET[2:] for t in x) for x in sets),
               sum(any(t[2:] == ("002", "861") for t in x) for x in sets), *counts]


def build(fields, clean):
    full = defaultdict(set)
    locations = defaultdict(set)
    groups = defaultdict(set)
    for t, k, site, carrier, quality in clean:
        if k in CYLINDER or len(t) != 4:
            continue
        full[t].add(k)
        meta = fields[k][0]
        locations[t].add(site)
        groups["full"].add(t)
        groups["site " + site].add(t)
        groups["class " + carrier].add(t)
        if quality in GOOD:
            groups["fair+"].add(t)
            if carrier == "SEAL":
                groups["fair+ seals"].add(t)
                if meta["material"] == "Steatite" and meta["shape"] == "square":
                    groups["fair+ square steatite seals"].add(t)
                    groups["fair+ square steatite seals " + site].add(t)
    groups["two keys"] = {t for t in full if len(full[t]) >= 2}
    groups["two sites"] = {t for t in full if len(locations[t]) >= 2}
    cuts = all_cuts(full)
    assert len(full) == 378
    info = []
    for i, square in enumerate(squares(full, 2), 1):
        a, b, c, d = square
        alternatives = cuts[tuple(sorted(square))]
        assert 2 in alternatives
        assert (alternatives == [2]) == (a[1] != c[1] and a[2] != b[2])
        witnesses = [" ".join(map(str, sorted(full[t]))) for t in square]
        matching = sorted(label for label, pool in groups.items() if set(square) <= pool)
        info.append([i, *(" ".join(t) for t in (a[:2], c[:2], a[2:], b[2:])),
                     " ".join(map(str, alternatives)), min(len(full[t]) for t in square),
                     *witnesses, " | ".join(matching)])
    assert len(info) == 24
    tests = []
    for label, pool in sorted(groups.items()):
        applicable = [values for key, values in cuts.items() if set(key) <= pool]
        stats = [sum(i in v for v in applicable) for i in (1, 2, 3)]
        unique = [applicable.count([i]) for i in (1, 2, 3)]
        tests.append([label, len(pool), *stats, *unique])
    return info, tests


def outline(fields, clean):
    """Test only the final-position distinction. This is not a full re-editing of the corpus."""
    for name in ("all", "seals", "fair+ square steatite seals"):
        source = set()
        for t, k, site, carrier, quality in clean:
            if len(t) != 4 or k in CYLINDER or (name != "all" and carrier != "SEAL"):
                continue
            row = fields[k][0]
            if name.startswith("fair") and (quality not in GOOD or row["shape"] != "square"
                                            or row["material"] != "Steatite"):
                continue
            source.add(t)
        for collapse in (False, True):
            pool = {t[:3] + ("817",) if collapse and t[-1] == "861" else t for t in source}
            cuts = all_cuts(pool)
            selected = tuple(sorted(a + b for a in [("390", "003"), ("520", "220")]
                                    for b in [("002", "817" if collapse else "861"), ("368", "817")]))
            assert cuts[selected] == [2]
            yield [name, "merge_final" if collapse else "separate", len(pool),
                   sum(2 in v for v in cuts.values()), list(cuts.values()).count([2]),
                   " ".join(map(str, cuts[selected]))]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    fields, _, clean = read(args.data)
    info, tests = build(fields, clean)
    for name, head, data in (
        ("exclusions", "sample other_designs four squares with_060550 with_002861 left1 right1 left2 right2 left3 right3", dropouts(clean)),
        ("outlines", "sample treatment designs cut2 only2 cuts_for_four_seals", outline(fields, clean)),
        ("sets", "id first second end_x end_y compatible_cuts minimum_keys first_x first_y second_x second_y subsets", info),
        ("filters", "sample designs cut1 cut2 cut3 only1 only2 only3", tests),
    ):
        out = io.StringIO()
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(head.split())
        writer.writerows(data)
        path = OUT / (name + ".csv")
        if args.write:
            path.write_text(out.getvalue(), encoding="utf-8")
        if path.read_text(encoding="utf-8") != out.getvalue():
            raise ValueError("Mismatch in " + str(path))
        print("Verified", name)


if __name__ == "__main__":
    main()
