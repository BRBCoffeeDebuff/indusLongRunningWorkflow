"""Study 125. Check site concentration and conditional continuations for CH 2529 G."""
import argparse
import csv
import io
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

from boundaries import GOOD, STUDIES, read

OUT = STUDIES / "125-axe"
AXE = 5272
MD = "Mohenjo-daro"
PEAKS = {"460", "463"}


def normal(q):
    return tuple("460" if x in PEAKS else x for x in q)


def pairs(q):
    return set(zip(q, q[1:]))


def sites(fields, clean):
    # Use each seal key with just one qualifying field once. Exclude ambiguous lengths.
    seals = [(q, k, s, g) for q, k, s, m, g in clean if m == "SEAL" and s != "Unknown"]
    counts = Counter(k for q, k, s, g in seals)
    seals = [(normal(q), k, s, g) for q, k, s, g in seals if counts[k] == 1]
    by_pair = defaultdict(set)
    for q, k, s, g in seals:
        for p in pairs(q):
            by_pair[p].add(k)
    md = {k for q, k, s, g in seals if s == MD}
    hit = by_pair["460", "503"]
    peers = [(a, b, len(keys & md), " ".join(map(str, sorted(keys))))
             for (a, b), keys in by_pair.items() if len(keys) == len(hit)]
    yield "peers", "first second mohenjo_daro seal_keys", peers
    strata, results = [], []
    for name, keep in [("all", lambda q, g: True),
                       ("fair_or_better", lambda q, g: g in GOOD),
                       ("has_peak", lambda q, g: "460" in q),
                       ("has_upright", lambda q, g: "503" in q)]:
        groups = defaultdict(set)
        for q, k, s, g in seals:
            if keep(q, g):
                groups[fields[k][0]["type"], len(q)].add(k)
        pool = set().union(*groups.values())
        prob = 1.0
        for (kind, length), keys in groups.items():
            n = len(keys & hit)
            if n:
                p = math.comb(len(keys & md), n) / math.comb(len(keys), n)
                prob *= p
                strata.append((name, kind, length, len(keys), len(keys & md), n,
                               len(keys & hit & md), round(p, 7)))
        results.append((name, len(pool), len(pool & md), len(pool & hit),
                        len(pool & hit & md), round(prob, 7)))
    yield "strata", "pool type length keys md pair md_pair chance_all_md", strata
    yield "sites", "pool keys md pair md_pair matched_chance_all_md", results


def neighbours(designs, middle=True):
    """For each distinct line, ask the others with the same opening for their next sign."""
    groups = defaultdict(set)
    for q in designs:
        groups[q[:3] if middle else (q[0], q[2])].add(q)
    for group in groups.values():
        if len(group) < 3:
            continue
        for q in group:
            train = group - {q}
            votes = {x[3] for x in train}
            pred = next(iter(votes)) if len(votes) == 1 else "-"
            yield ("exact" if middle else "outer", " ".join(q), len(train),
                   pred, q[3], int(pred == q[3]), int(q[3] == "002"))


def fits(q, middle, reverse, end):
    window = q[-3:] if end else q[:3]
    if reverse:
        window = window[::-1]
    return (len(window) == 3 and window[0] == "740" and window[2] == "503"
            and (middle is None or window[1] in middle))


def extensions(clean):
    designs = {q for q, k, *_ in clean if k != AXE and len(q) == 5}
    for key, mid in [("463", {"463"}), ("460", {"460"}), ("peaks", PEAKS), ("any", None)]:
        for reverse in (False, True):
            for end in (False, True):
                d = {q for q in designs if fits(q, mid, reverse, end)}
                yield (key, "503_X_740" if reverse else "740_X_503", "end" if end else "start",
                       len(d), sum(q[1 if end else 3] == "002" for q in d),
                       " | ".join(" ".join(q) for q in sorted(d)))
    for key, d in [("all", designs), ("starts_740", {q for q in designs if q[0] == "740"}),
                   ("third_503", {q for q in designs if q[2] == "503"})]:
        yield (key, "-", "start", len(d), sum(q[3] == "002" for q in d), "")


def variants(fields, cat):
    for k, rows in fields.items():
        code = cat.get(k, {}).get("text_code", "")
        for r in rows:
            raw = r["text"]
            if "463" in raw:
                if raw == code:
                    status = "same"
                elif raw.replace("463", "460") == code:
                    status = "substitution_only"
                elif any(other["text"] == code for other in rows):
                    status = "other_field"
                else:
                    status = "more_changes"
                yield (r["id"], r["cisi"], raw, code, status)


def contexts(fields, clean):
    # Keep only a single sign on each side. No borrowing across boundaries.
    frames = defaultdict(lambda: defaultdict(set))
    for q, k, *_ in clean:
        if k == AXE:
            continue
        for a, p, b in zip(q, q[1:], q[2:]):
            if p in PEAKS:
                frames[a, b][p].add((q, k))
    for (a, b), group in frames.items():
        for p in PEAKS:
            rows = group[p]
            ids = sorted({k for q, k in rows})
            yield (a, b, p, len({q for q, k in rows}), " ".join(map(str, ids)),
                   " ".join(fields[k][0]["cisi"] for k in ids))


def register(fields, cat, clean):
    eligible = {(k, q) for q, k, *_ in clean}
    for k, rows in fields.items():
        a, b = rows[0], cat.get(k, {})
        reasons = set()
        for r in rows:
            if re.search("(460|463)-(495|503)", r["text"]):
                reasons.add("pair")
        for r in rows:
            q = tuple(r["text"][1:-1].split("-"))
            if (k, q) in eligible and len(q) == 5 and fits(q, None, False, False):
                reasons.add("parallel")
        if k in {66, 119, 120, 121, AXE}:
            reasons.add("court")
        if reasons:
            yield (k, a["cisi"], " ".join(sorted(reasons)), a["site"], a["type"],
                   a["condition"], a["area-section"], a["room-grid"], b.get("excavation"),
                   b.get("m77id"), " / ".join(r["text"] for r in rows), b.get("text_code"))


def tables(fields, cat, clean):
    yield ("objects", "key object reason site type condition area room excavation m77 fields catalogue",
           register(fields, cat, clean))
    yield "variants", "field object fields catalogue comparison", variants(fields, cat)
    yield "inventory", "code fields catalogue_records", [
        (p, sum(p in r["text"] for rows in fields.values() for r in rows),
         sum(p in b["text_code"] for b in cat.values())) for p in PEAKS]
    yield "contexts", "left right peak designs keys objects", contexts(fields, clean)
    yield from sites(fields, clean)
    yield "extensions", "middle order at designs adjacent_002 lines", extensions(clean)
    designs = {q for q, k, *_ in clean if k != AXE and len(q) == 5}
    checks = [r for use in [True, False] for r in neighbours(designs, use)]
    yield "trials", "rule hidden_line neighbours prediction actual correct actual_002", checks
    summary = []
    for rule in ("exact", "outer"):
        for size in ("two", "two_plus"):
            pool = [r for r in checks if r[0] == rule and (size == "two_plus" or r[2] == 2)]
            tried = [r for r in pool if r[3] != "-"]
            summary.append((rule, size, len(pool), len(tried), sum(r[5] for r in tried),
                            sum(r[6] for r in tried), sum(r[3] == "002" for r in tried),
                            sum(r[3] == r[4] == "002" for r in tried)))
    yield "calibration", "rule neighbours eligible called correct actual_002 called_002 correct_002", summary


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
