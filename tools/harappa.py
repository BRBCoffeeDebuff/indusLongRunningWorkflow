"""Study 98. Compare separate upright counts across the two Harappa mounds."""
import argparse
import csv
import io
import re
from collections import Counter, defaultdict
from pathlib import Path

from boundaries import GOOD, STUDIES, contains, read

OUT = STUDIES / "098-harappa"
TALL = {f"{30+n:03}": n for n in range(1, 10)}
TARGET = ("002", "861", "416")
GROUPS = ["390 003", "520 220", "002 861", "368 817", "520 220 415", "002 861 416",
          "861 416", "416", "690 368 817"]
CASES = {476, 488, 518, 621, 665, 762, 1792}


def joined(t):
    return " ".join(t)


def show(items):
    return " ".join(map(str, sorted(items)))


def count(t):
    if len(t) == 2 and "700" in t:
        return sum(TALL.get(s, 0) for s in t)
    return 0


def matches(t, p, mirror):
    return contains(t, p) or (mirror and contains(t, p[::-1]))


def paired(fields, clean):
    complete = defaultdict(list)
    for t, k, site, carrier, grade in clean:
        if site == "Harappa" and carrier == "TAB":
            complete[k].append(t)
    result = []
    for k, ts in sorted(complete.items()):
        if len(ts) != 2 or len(fields[k]) != 2 or sum(bool(count(t)) for t in ts) != 1:
            continue
        m = fields[k][0]
        part, marks = sorted(ts, key=count)
        area = m["area-section"]
        mound = "ET" if area.startswith(("ETTrench", "ET-")) else area[:1] if area.startswith(("E", "F")) else "-"
        result.append((k, mound, m["type"], m["condition"], part, count(marks), marks))
    assert len(result) == 289 and len({r[4] for r in result}) == 191
    return result


def summary(sample):
    for variant, reverse in [("display", False), ("either", True)]:
        for group in GROUPS:
            pair = tuple(group.split())
            for test, subset in [("all", sample), ("incised", [r for r in sample if r[2] == "TAB:I"]),
                                 ("fair+", [r for r in sample if r[3] in GOOD])]:
                chosen = [r for r in subset if matches(r[4], pair, reverse)]
                distinct = {(min(t, t[::-1]) if reverse else t, n) for *_, t, n, marks in chosen}
                counts = Counter(n for t, n in distinct)
                yield [variant, group, test, len(chosen), len({t for t, _ in distinct}), len(distinct),
                       *(counts[n] for n in range(1, 10)), show(r[0] for r in chosen)]


def transfer(sample):
    result, trials = [], []
    for name, subset in [
        ("all", sample), ("incised", [r for r in sample if r[2] == "TAB:I"]),
        ("fair+", [r for r in sample if r[3] in GOOD]),
        ("omit_target", [r for r in sample if r[4] not in (TARGET, TARGET[::-1])]),
        ("omit_1995", [r for r in sample if r[0] not in (621, 665)]),
        ("mirror", sample), ("E_plus_ET", sample)
    ]:
        index = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
        for k, area, style, grade, t, n, _ in subset:
            key = min(t, t[::-1]) if name == "mirror" else t
            if name == "E_plus_ET" and area == "ET":
                area = "E"
            index[area][key][n].append(k)
        for src, dst in [("E", "F"), ("F", "E")]:
            train, test = index[src], index[dst]
            histogram = Counter(n for vals in train.values() for n in vals)
            mode = min(histogram, key=lambda n: (-histogram[n], n))
            perf = Counter()
            for t, values in sorted(test.items()):
                known = train.get(t, {})
                for n, keys in sorted(values.items()):
                    perf["total"] += 1
                    perf["mode_all"] += int(n == mode)
                    if not known:
                        perf["unseen"] += 1
                        continue
                    guess = next(iter(known)) if len(known) == 1 else None
                    trials.append([name, src, dst, joined(t), show(known), n, mode, guess or "",
                                   show(k for ids in known.values() for k in ids), show(keys)])
                    if guess is None:
                        perf["ambiguous"] += 1
                        continue
                    perf["scored"] += 1
                    perf["correct"] += int(n == guess)
                    perf["baseline"] += int(n == mode)
            result.append([name, src, dst, len(train), sum(histogram.values()), len(test), mode,
                           *(perf[x] for x in ("total", "unseen", "ambiguous", "scored", "correct",
                                                "baseline", "mode_all"))])
    return result, trials


def evidence(fields, cat, sample):
    selected = {k for k, area, ty, gr, t, n, marks in sample
                if any(matches(t, tuple(g.split()), True) for g in GROUPS)}
    selected |= CASES | {484, 487, 489, 574, 666, 1793, 310, 304, 786, 892, 1027, 35, 33, 282, 827, 1061, 1845}
    selected.update(k for k, rows in fields.items() if rows[0]["site"] == "Harappa"
                    and rows[0]["type"].startswith("TAB") and any(
                        g.replace(" ", "-") in r["text"] for r in rows for g in GROUPS[:4]))
    extra, _ = paired_validation(fields, cat, sample)
    for entry in extra:
        for values in [entry[4], entry[-1]]:
            selected.update(int(k) for k in values.split())
    _, trials = transfer(sample)
    for trial in trials:
        for values in trial[-2:]:
            selected.update(int(k) for k in values.split())
    for k in sorted(selected):
        m = fields[k][0]
        other = cat.get(k, {})
        label = other.get("cisi", "").strip(" <>")
        same = other.get("site") == m["site"] and (label or "-") == m["cisi"]
        yield [k, m["cisi"], m["site"], m["type"], m["condition"], m["preservation"], m["shape"],
               m["cross-section"], m["symbol"], m["area-section"], m["excavation-idno"],
               m["horizontal(mm)"], m["vertical(mm)"], m["thickness(mm)"],
               " | ".join(q["text"] for q in fields[k]),
               *(other.get(x, "") if same else "" for x in ("excavation", "id_no", "text_code"))]


def fragment(clean, sample, fields):
    four_keys = {z[0] for z in sample if z[5] == 4}
    for name, pool in [
        ("all", clean),
        ("tablets", [r for r in clean if r[3] == "TAB"]),
        ("harappa_incised", [r for r in clean if r[2] == "Harappa" and fields[r[1]][0]["type"] == "TAB:I"]),
        ("four", [r for r in clean if r[1] in four_keys and not count(r[0])]),
        ("opposite_order", clean),
        ("alternate_outline", clean),
    ]:
        for exclude in (False, True):
            eligible = defaultdict(set)
            for t, k, *_ in pool:
                if k == 762 or (exclude and k in CASES):
                    continue
                seq = t[::-1] if name == "opposite_order" else t
                eligible[seq].add(k)
            ends = ("817", "416") if name == "alternate_outline" else TARGET[-2:]
            hits = {t for t in eligible if t[-2:] == ends}
            ids = {k for t in hits for k in eligible[t]}
            yield [name, int(exclude), len(eligible), len(hits), len(ids),
                   " | ".join(joined(t) for t in sorted(hits)), show(ids)]


def era(k, fields, cat):
    if k in (621, 665, 762):
        return None
    m = fields[k][0]
    d = cat.get(k, {})
    if d.get("site") != m["site"] or (d.get("cisi", "").strip(" <>") or "-") != m["cisi"]:
        return None
    if re.match(r"^H(?:[89]\d|20\d\d)-", m["excavation-idno"]):
        return "modern"
    if re.fullmatch(r"[1-9]\d*", str(d.get("m77id", "")).strip()):
        return "earlier"
    return None


def restoration(fields, cat, clean):
    earlier = defaultdict(set)
    recent = defaultdict(set)
    for t, k, site, carrier, grade in clean:
        if site != "Harappa" or carrier != "TAB":
            continue
        group = era(k, fields, cat)
        if group == "earlier":
            earlier[t].add(k)
        elif group == "modern":
            recent[t].add(k)
    assert not {k for s in earlier.values() for k in s} & {k for s in recent.values() for k in s}
    cases, stats = [], []
    for mode in ("suffix", "equal_length", "suffix_excluding_exact"):
        for size in ("three", "longer", "at_least_three"):
            perf = Counter()
            for t, keys in sorted(recent.items()):
                if len(t) < 3 or (size == "three" and len(t) != 3) or (size == "longer" and len(t) < 4):
                    continue
                pool = {s for s in earlier if len(s) >= len(t) and s[1-len(t):] == t[1:]}
                if mode == "equal_length":
                    pool = {s for s in pool if len(s) == len(t)}
                if mode == "suffix_excluding_exact":
                    pool.discard(t)
                guesses = {s[-len(t)] for s in pool}
                guess = next(iter(guesses)) if len(guesses) == 1 else ""
                perf["total"] += 1
                perf["seen"] += int(bool(pool))
                perf["predict"] += int(bool(guess))
                perf["hit"] += int(guess == t[0])
                perf["exact"] += int(guess == t[0] and t in pool)
                if size == "at_least_three":
                    cases.append([mode, joined(t), show(keys), len(pool), show(guesses), guess,
                                  int(guess == t[0]), int(t in pool),
                                  show({k for s in pool for k in earlier[s]})])
            stats.append([mode, size, len(earlier), *(perf[k] for k in ("total", "seen", "predict", "hit", "exact"))])
    return cases, stats


def paired_validation(fields, cat, sample):
    rows = defaultdict(lambda: defaultdict(set))
    for k, area, ty, grade, t, n, marks in sample:
        if len(t) >= 3:
            rows[era(k, fields, cat)][t, n].add(k)
    train, test = rows["earlier"], rows["modern"]
    hist = Counter(t[0] for t, n in train)
    mode = min(hist, key=lambda s: (-hist[s], s))
    details, summary = [], []
    for same_length in (False, True):
        for use_number in (False, True):
            score = Counter()
            for (t, n), keys in sorted(test.items()):
                candidates = {(p, x) for p, x in train if len(p) >= len(t) and p[1-len(t):] == t[1:]
                              and (not use_number or n == x) and (not same_length or len(p) == len(t))}
                guesses = {p[-len(t)] for p, x in candidates}
                guess = next(iter(guesses)) if len(guesses) == 1 else ""
                score["observed"] += int(bool(guesses))
                if guess:
                    score["scored"] += 1
                    score["correct"] += int(t[0] == guess)
                    score["baseline"] += int(t[0] == mode)
                    score["copy"] += int(t[0] == guess and any(t == p for p, x in candidates))
                if candidates:
                    trainkeys = {k for v in candidates for k in train[v]}
                    details.append([int(same_length), int(use_number), joined(t), n, show(keys),
                                    show(guesses), guess, int(t[0] == guess), show(trainkeys)])
            summary.append([int(same_length), int(use_number), len(train), len(test), mode,
                            *(score[x] for x in ("observed", "scored", "correct", "baseline", "copy"))])
    return details, summary


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    fields, cat, clean = read(args.data)
    sample = paired(fields, clean)
    scores, trials = transfer(sample)
    recovery, rates = restoration(fields, cat, clean)
    details, comparison = paired_validation(fields, cat, sample)
    tables = [
        ("count_test", "same_length same_count train test mode has_match scored correct baseline right_with_same_line", comparison),
        ("count_trials", "same_length same_count hidden_design n recent_keys candidates prediction correct earlier_keys", details),
        ("recovery", "mode design recent_keys parallels candidates prediction correct same_design earlier_keys", recovery),
        ("validation", "mode size reference_designs eligible has_parallel predictions correct correct_with_exact", rates),
        ("pairs", "key mound type grade companion n marks",
         ([k, a, ty, q, joined(t), n, joined(marks)] for k, a, ty, q, t, n, marks in sample)),
        ("groups", "orientation group subset keys designs combinations n1 n2 n3 n4 n5 n6 n7 n8 n9 ids", summary(sample)),
        ("transfer", "subset train test train_designs train_pairs test_designs mode test_pairs unseen ambiguous scored correct baseline mode_all", scores),
        ("trials", "subset train test design known_counts actual mode prediction train_keys test_keys", trials),
        ("fragment", "subset omit_family eligible_designs endings keys matches ids", fragment(clean, sample, fields)),
        ("objects", "key label site type grade preservation shape section symbol area field length width thickness fields reference id_no other_reading", evidence(fields, cat, sample)),
    ]
    for name, heading, data in tables:
        buffer = io.StringIO()
        writer = csv.writer(buffer, lineterminator="\n")
        writer.writerow(heading.split())
        writer.writerows(data)
        path = OUT / (name + ".csv")
        if args.write:
            path.write_text(buffer.getvalue(), encoding="utf-8")
        if path.read_text(encoding="utf-8") != buffer.getvalue():
            raise ValueError(f"Mismatch in {path}")
        print("Verified", name)


if __name__ == "__main__":
    main()
