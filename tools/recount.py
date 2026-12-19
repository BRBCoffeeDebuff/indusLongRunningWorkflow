"""Reproduce the disc and sign-pair counts from the pinned transcription CSV."""
import argparse
import csv
import hashlib
import io
import re
from collections import Counter, defaultdict
from pathlib import Path

STUDIES = Path(__file__).resolve().parents[1] / "docs" / "studies"
SOURCE_SHA256 = "b8dcb325a2e2cd3cde12ac12e7a418b0348e45713c9ee28aad81b645d2ac5ee4"
DISC = tuple("400 740 920 320 233 240 798".split())
DISC_FAMILY = {"H-248", "H-1922", "H-762", "H-763"}
EXCLUDE = {"H-248", "H-1922", "M-935", "M-1601"}
FRAGMENTS = {"H-762": DISC[3:], "H-763": DISC[:5]}


def load(path):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SOURCE_SHA256:
        raise ValueError("Unexpected CSV checksum. See docs/methods.md for the pinned file.")
    rows = list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))
    lines = []
    first = {}
    for row in rows:
        key = int(row["id"].split(".")[0])
        meta = first.setdefault(key, row)
        text = row["text"]
        if key == 6000 or row["complete"] != "Y" or not re.fullmatch(r"\+\d{3}(-\d{3})*\+", text):
            continue
        seq = tuple(text[1:-1].split("-"))
        if {"000", "999"}.isdisjoint(seq):
            lines.append((seq, meta["cisi"], meta["site"], meta["type"].split(":")[0], meta["condition"]))
    if len(lines) != 3591 or len({x[0] for x in lines}) != 2157:
        raise ValueError("Unexpected number of complete lines or designs.")
    for name, fragment in FRAGMENTS.items():
        if not any(r["cisi"] == name and "-".join(fragment) in r["text"] for r in rows):
            raise ValueError(f"Check the recorded fragment for {name}.")
    return lines


def contains(line, part):
    return any(line[i:i + len(part)] == part for i in range(len(line) - len(part) + 1))


def orders(lines):
    other = {seq for seq, name, *_ in lines if name not in DISC_FAMILY}
    pairs = Counter(step for seq in other for step in zip(seq, seq[1:]))
    for seq in (DISC, DISC[::-1]):
        for i in range(len(seq)):
            order = seq[i:] + seq[:i]
            counts = [pairs[x] for x in zip(order, order[1:])]
            yield [" ".join(order), sum(n > 0 for n in counts), " ".join(map(str, counts)),
                   *(int(contains(order, f)) for f in FRAGMENTS.values())]


def frequency(lines):
    subsets = {
        "all": lines,
        "fair_or_better": [row for row in lines if row[4] in {"Fair", "Good", "Fine"}],
        "seals": [row for row in lines if row[3] == "SEAL"],
        "exclude_discs_and_short_match": [row for row in lines if row[1] not in EXCLUDE],
        "outside_harappa": [row for row in lines if row[2] != "Harappa"],
    }
    for name, subset in subsets.items():
        unique = {x[0] for x in subset}
        yield [name, len(unique), *(sum(contains(t, part) for t in unique)
                                   for part in (DISC[3:4], DISC[2:4], DISC[1:4]))]


def matched(lines):
    """Compare the same position in other designs. No pooling of control rows across strata."""
    for removal in (False, True):
        pool = [row for row in lines if not removal or row[1] not in EXCLUDE]
        for depth in range(3):
            groups = defaultdict(set)
            for seq, _, site, carrier, _ in pool:
                context = ((), (site, carrier), (site, carrier, len(seq)))[depth]
                groups[context].add(seq)
            for offset, wanted in ((1, "920"), (2, "740")):
                for context, designs in sorted(groups.items()):
                    # For the 740 comparison, fix the middle sign at 920 in both sets.
                    slots = defaultdict(list)
                    for seq in sorted(designs):
                        for i in range(offset, len(seq)):
                            if offset == 1 or seq[i - 1] == "920":
                                slots[i].append(seq)
                    for i, choices in sorted(slots.items()):
                        controls = [t for t in choices if t[i] != "320"]
                        hits = sum(t[i - offset] == wanted for t in controls)
                        for seq in choices:
                            if seq[i] == "320":
                                yield ["restricted" if removal else "all", wanted,
                                       ("position", "site_class", "site_class_length")[depth],
                                       context[0] if context else "", context[1] if context else "",
                                       " ".join(seq), i + 1, int(seq[i - offset] == wanted),
                                       hits, len(controls)]


def summarize(details):
    groups = defaultdict(list)
    for row in details:
        groups[tuple(row[:3])].append(row)
    for key, group in groups.items():
        usable = [row for row in group if row[-1]]
        expected = sum(row[-2] / row[-1] for row in usable)
        yield [*key, len(group), len(usable), sum(row[-3] for row in usable), f"{expected:.3f}"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", type=Path)
    parser.add_argument("--write", action="store_true", help="Replace the four derived CSV files")
    args = parser.parse_args()
    lines = load(args.corpus)
    details = list(matched(lines))
    outputs = [
        ("093-discs/orders.csv", "order supported pair_counts H-762 H-763", orders(lines)),
        ("094-sign-pair/frequency.csv", "subset lines has_320 has_920_320 has_740_920_320", frequency(lines)),
        ("094-sign-pair/comparisons.csv", "subset tested match site class line position hit control_hits controls", details),
        ("094-sign-pair/results.csv", "subset tested match total comparable observed expected", summarize(details)),
    ]
    for name, header, rows in outputs:
        stream = io.StringIO()
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)
        path = STUDIES / name
        if args.write:
            path.write_text(stream.getvalue(), encoding="utf-8")
        elif path.read_text(encoding="utf-8") != stream.getvalue():
            raise SystemExit(f"Mismatch in {name}")
        print("Wrote" if args.write else "Verified", name)


if __name__ == "__main__":
    main()
