"""Study 108. Context of the loops and the findspots of square seals."""
import argparse
import csv
import io
import itertools
import random
import re
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

from boundaries import GOOD, read
from recount import STUDIES

ROOT = STUDIES / "108-five"
N = 20000
FORK = {375, 1250, 1692}
CODES = re.compile(r"\d{3}")


def windows(fields):
    for k, faces in fields.items():
        for r in faces:
            for line, raw in enumerate(r["text"].split("/"), 1):
                q = CODES.findall(raw)
                if set(q) & {"171", "130", "035"}:
                    yield [k, r["id"], line, r["cisi"], r["site"], r["type"], r["condition"],
                           r["excavation-idno"], raw]


def votes(clean):
    # Count distinct complete designs. Treat the adjacent token as the prediction target.
    for scope in ("outside_fork", "other_sites", "Harappa_only", "Harappa_tablets"):
        for strict in (False, True):
            seqs = {q for q, k, s, medium, grade in clean if k not in FORK
                    and (not strict or grade in GOOD) and (
                        scope == "outside_fork" or (scope == "other_sites" and s != "Harappa") or
                        (scope.startswith("Harappa") and s == "Harappa"
                         and (scope == "Harappa_only" or medium == "TAB")))}
            for anchor, offset in (("171", -1), ("035", 1)):
                choices = Counter()
                for q in seqs:
                    for i, token in enumerate(q):
                        if token == anchor:
                            j = i+offset
                            choices[q[j] if 0 <= j < len(q) else "edge"] += 1
                for token, n in sorted(choices.items()):
                    yield [scope, int(strict), anchor, offset, token, n, sum(choices.values())]


def holdouts(clean):
    # The training corpus excludes the whole test site, even for shared designs.
    for strict in (False, True):
        bysite = defaultdict(set)
        for q, k, site, _, grade in clean:
            if k not in FORK and site != "Unknown" and (not strict or grade in GOOD):
                bysite[site].add(q)
        for site, designs in sorted(bysite.items()):
            pool = set().union(*(v for s, v in bysite.items() if s != site))
            for anchor, offset in (("171", -1), ("035", 1)):
                for q in sorted(designs):
                    for i, t in enumerate(q):
                        if t != anchor or not 0 <= i+offset < len(q):
                            continue
                        donors = {p for p in pool if p != q}
                        counts = Counter(p[j+offset] for p in donors for j, a in enumerate(p)
                                         if a == anchor and 0 <= j+offset < len(p))
                        top = " ".join(sorted(x for x in counts if counts[x] == max(counts.values())))
                        yield [int(strict), site, " ".join(q), anchor, q[i+offset], top,
                               sum(counts.values()), int(top == q[i+offset])]


def measured():
    with (ROOT / "widths.csv").open() as file:
        values = list(csv.DictReader(file))
    for x in values:
        if x["object"] == "L-12":
            continue
        ratio = (int(x["loop_end"])-int(x["last_bar"])) / int(x["bar_height"])
        for t in values:
            if t["object"] != "L-12":
                continue
            for shift in (-4, 0, 4):
                room = int(t["limit"])-int(t["last_bar"])+shift
                needed = int(t["bar_height"])*ratio
                yield [x["object"], t["estimate"], shift, round(ratio, 3), room,
                       round(needed, 2), int(needed <= room)]


def seals(fields, catalog, mode):
    for k in sorted(fields.keys() & catalog.keys()):
        r = catalog[k]
        south = r["area"] == "DK" and r["section"].replace(" ", "") == "G.(S)"
        if (r["site"] != "Mohenjo-daro" or not r["area"].strip() or south == (mode == "other")
                or r["type"] != "SEAL:S"
                or not re.fullmatch(r"\d+[A-Z]?", r["block"])
                or not re.fullmatch(r"[IVX]+", r["house"]) or not r["room"].isdigit()
                or not re.fullmatch(r"-\d+(?:\.\d+)?", r["depth"])):
            continue
        if mode == "graded" and r["text_condition"] not in GOOD:
            continue
        codes = r["text_code"] if mode != "faces" else " ".join(a["text"] for a in fields[k])
        symbols = frozenset(CODES.findall(codes)) - {"000", "999"}
        if symbols:
            yield dict(key=k, object=fields[k][0]["cisi"], field=r["excavation"], no=r["id_no"],
                       area=r["area"], section=r["section"].replace(" ", ""),
                       block=r["block"], house=r["house"], room=r["room"], depth=Decimal(r["depth"]),
                       period=r["period"].strip(), phase=r["phase"].strip(), grade=r["text_condition"],
                       motif=r["symbol"], source=codes, symbols=symbols)


def neighbors(records, tol):
    for i, j in itertools.combinations(range(len(records)), 2):
        a, b = records[i], records[j]
        if (all(a[x] == b[x] for x in ("area", "section", "block", "house", "room"))
                and abs(a["depth"]-b["depth"]) <= tol):
            yield i, j


def strata(r, scheme):
    if scheme == "block":
        return r["area"], r["section"], r["block"]
    if scheme == "depth":
        return r["block"], int(-r["depth"]//2)
    if scheme == "animal":
        return r["block"], r["motif"].split(":")[0]
    return r["block"], r["period"], r["phase"]


def simulate(records, edges, scheme, freq, cap, trials=N):
    # Relocate the design as a whole. Sample without replacement in each stratum.
    rng = random.Random(108)
    marks = [frozenset(x for x in r["symbols"] if freq[x] <= cap) for r in records]
    pool = defaultdict(list)
    assigned = defaultdict(list)
    for i, r in enumerate(records):
        pool[strata(r, scheme)].append(marks[i])
    for i in sorted(set(itertools.chain.from_iterable(edges))):
        assigned[strata(records[i], scheme)].append(i)
    groups = [(pool[key], ids) for key, ids in assigned.items()]
    hits = [None] * len(records)
    observed = sum(not marks[i].isdisjoint(marks[j]) for i, j in edges)
    result = Counter()
    for _ in range(trials):
        for options, ids in groups:
            for i, value in zip(ids, rng.sample(options, len(ids))):
                hits[i] = value
        result[sum(not hits[i].isdisjoint(hits[j]) for i, j in edges)] += 1
    ge = sum(v for k, v in result.items() if k >= observed)
    return [observed, trials, ge, round((1+ge)/(1+trials), 5),
            round(sum(k*v for k, v in result.items())/trials, 4)]


def spatial(fields, catalog):
    register, comparisons, experiments = [], [], []
    for mode in ("catalog", "graded", "faces", "other"):
        records = list(seals(fields, catalog, mode))
        freq = Counter(token for r in records for token in r["symbols"])
        for row in records:
            register.append([mode, *[x for k, x in row.items() if k != "symbols"]])
        for distance in ("0.1", "0.5", "2"):
            edges = list(neighbors(records, Decimal(distance)))
            for i, j in edges:
                a, b = records[i], records[j]
                shared = sorted(a["symbols"] & b["symbols"])
                comparisons.append([mode, distance, a["key"], b["key"], a["object"], b["object"],
                                    a["area"], a["section"], a["block"], a["house"], a["room"], a["depth"], b["depth"],
                                    " ".join(shared), " ".join(str(freq[x]) for x in shared)])
            for cap in (2, 3, 5):
                if mode == "other" and cap != 2:
                    continue
                if mode in ("graded", "faces") and (cap != 2 or distance != "0.1"):
                    continue
                schemes = ("block", "phase", "depth", "animal") if cap == 2 else ("block", "phase")
                for scheme in (("block",) if mode == "other" else schemes):
                    summary = simulate(records, edges, scheme, freq, cap)
                    experiments.append([mode, distance, cap, scheme, len(records), len(edges),
                                        sum(2 <= x <= cap for x in freq.values()), *summary])
    return register, comparisons, experiments


def main():
    p = argparse.ArgumentParser()
    p.add_argument("data", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    fields, catalog, clean = read(args.data)

    def table(name, header, rows):
        dest = ROOT / (name + ".csv")
        stream = io.StringIO()
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)
        if args.write:
            dest.write_text(stream.getvalue(), encoding="utf8")
        elif dest.read_text(encoding="utf8") != stream.getvalue():
            raise ValueError("Mismatch in " + name)

    table("lines", "key field line object site medium grade excavation raw", windows(fields))
    table("votes", "scope graded anchor offset prediction designs total", votes(clean))
    table("holdouts", "graded site design anchor actual top donors hit", holdouts(clean))
    table("space", "template limit allowance ratio available needed fits", measured())
    register, pairs, results = spatial(fields, catalog)
    table("register", "mode key object field entry area section block house room depth period phase grade motif codes", register)
    table("pairs", "mode cutoff key1 key2 first second area section block house room depth1 depth2 shared frequencies", pairs)
    table("shuffles", "mode cutoff max_frequency stratum seals pairs eligible_codes observed draws ge tail mean", results)
    print("Context, space and room comparisons checked.")


if __name__ == "__main__":
    main()
