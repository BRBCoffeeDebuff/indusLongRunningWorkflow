"""Study 106. Check measured discs, bar substitutions and Middle Town findspots."""
import argparse
import csv
import io
import re
from collections import Counter, defaultdict
from itertools import combinations
from math import prod
from pathlib import Path
from statistics import mean

from boundaries import GOOD, read
from recount import STUDIES

ROOT = STUDIES / "106-impressions"
BARS = set("031 032 033 034 035 036 037 039".split())
MEASURE = re.compile(r"weight|\bwt\b|\bgm|weigh[sed]+|grams?|litres?|capacity|millilit", re.I)


def records(name):
    with (ROOT / (name + ".csv")).open(encoding="utf8") as fp:
        return list(csv.DictReader(fp))


def measurements(cat, discs, scales):
    keys = {k for k, r in cat.items() if MEASURE.search(r["notes"])}
    assert keys == {int(d["key"]) for d in discs}
    masses = []
    for d in discs:
        row = cat[int(d["key"])]
        assert row["section"] == "Trench " + d["trench"]
        assert row["text_code"] == "+136-031+" and row["site"] == "Kanmer"
        assert sorted((row["horizontal_mm"], row["vertical_mm"])) == sorted(
            (float(d["side_a_mm"]), float(d["side_b_mm"])))
        assert max(row["thickness_min_mm"], row["thickness_max_mm"]) == float(d["thickness_mm"])
        mass = float(d["mass_g"])
        assert row["notes"] == f"Weight {mass:.1f} g."
        masses.append(mass)
    for s in scales:
        assert s["ratio"] == "16"
        lo, hi, target = (float(s[x]) for x in ("low_g", "high_g", "calculated_g"))
        for field, m in zip([d["field"] for d in discs] + ["mean"], masses + [mean(masses)], strict=True):
            yield [s["series"], field, f"{m:.3f}", int(lo <= m <= hi),
                   f"{100 * (m / target - 1):.2f}", f"{3 * target:.3f}"]


def predictions(discs, scales):
    """Leave out each impression. Size is a bounding box, not measured clay volume."""
    volumes = [prod(float(d[x]) for x in ("side_a_mm", "side_b_mm", "thickness_mm")) for d in discs]
    weights = [float(d["mass_g"]) for d in discs]
    for i, d in enumerate(discs):
        others = [j for j in range(len(discs)) if j != i]
        fixed = {s["series"]: float(s["calculated_g"]) for s in scales}
        fixed["common_mass"] = mean(weights[j] for j in others)
        fixed["box_volume"] = volumes[i] * mean(weights[j] / volumes[j] for j in others)
        for method, estimate in fixed.items():
            yield [method, d["field"], weights[i], f"{estimate:.4f}", f"{abs(weights[i]-estimate):.4f}"]


def links(fields, cat, register):
    by_id = defaultdict(list)
    for row in register:
        by_id["ASI " + row["accession"]].append(row["entry"])
    for k, r in cat.items():
        if r["site"] != "Dholavira" or not r["type"].startswith("TAG"):
            continue
        hits = by_id[r["id_no"]]
        if hits or "033" in r["text_code"] or r["text_code"] == "+032+":
            yield [k, r["id_no"], " ".join(hits), r["reference"] or r["notes"],
                   fields[k][0]["text"], r["text_condition"], r["symbol"]]


def frames(data, strict, local=False):
    """Hide a bar code and keep either a full field or three ordered neighbors."""
    out = defaultdict(lambda: defaultdict(set))
    for q, k, site, medium, grade in data:
        if len(q) < 2 or (strict and grade not in GOOD):
            continue
        for i, sign in enumerate(q):
            if sign in BARS:
                if local and (i == 0 or i + 2 >= len(q)):
                    continue
                left, right = (q[i-1:i], q[i+1:i+3]) if local else (q[:i], q[i+1:])
                out[left + ("*",) + right][sign].add(k)
    return out


def draw_count(rows, trait, control_stage=False, full_locus=False):
    """Count all relabelings reaching the observed peak in any one spatial group."""
    def key(i):
        cell = rows[i]["locus"]
        return cell if full_locus else "x".join(cell.split("x")[:2])

    def peak(indices):
        return max(Counter(map(key, indices)).values(), default=0)

    def stages(indices):
        return Counter(rows[i]["stage"] for i in indices)

    target = [i for i, r in enumerate(rows) if int(r[trait])]
    threshold, required = peak(target), stages(target)
    total = extreme = 0
    for subset in combinations(range(len(rows)), len(target)):
        if control_stage and stages(subset) != required:
            continue
        total += 1
        extreme += peak(subset) >= threshold
    return (len(rows), len(target), threshold, extreme, total)


def spatial(register):
    middle = [r for r in register if r["area"] == "Middle Town"]
    assert len(register) == 61 and len({r["accession"] for r in register}) == 60
    for trait in ("round_plain_unicorn", "two_reported", "token_or_possible"):
        for pool in ("all", "whole_or_nearly"):
            rows = [r for r in middle if pool == "all" or int(r[pool])]
            for stage in (False, True):
                for fine in (False, True):
                    counts = draw_count(rows, trait, stage, fine)
                    yield [trait, pool, "fixed" if stage else "free",
                           "locus" if fine else "square", *counts, f"{counts[-2]/counts[-1]:.6f}"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("data", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    fields, cat, data = read(args.data)
    register = records("register")

    def table(name, header, rows):
        buf = io.StringIO()
        writer = csv.writer(buf, lineterminator="\n")
        writer.writerow(header.split())
        writer.writerows(rows)
        path = ROOT / (name + ".csv")
        if args.write:
            path.write_text(buf.getvalue(), encoding="utf8")
        elif path.read_text(encoding="utf8") != buf.getvalue():
            raise ValueError(f"Mismatch in {name}.csv")

    table("fit", "series field mass_g inside_limits offset_pct triple_target_g",
          measurements(cat, records("kanmer"), records("standards")))
    table("predictions", "method field mass_g estimate_g absolute_error_g",
          predictions(records("kanmer"), records("standards")))
    table("links", "key accession register_entries source text condition image",
          links(fields, cat, register))
    table("spatial", "trait pool stage_resolution unit entries selected peak as_high assignments fraction",
          spatial(register))
    table("figures", "key catalogue site medium condition text",
          ([k, r["cisi"], r["site"], r["type"], rs[0]["condition"], r["text"]]
           for k, rs in fields.items() for r in rs if "136" in r["text"]))
    varying, totals, local = [], [], []
    for flag in (True, False):
        screen = "better" if flag else "all"
        windows = frames(data, flag, local=True)
        for context, vals in sorted(windows.items()):
            if len(vals) < 2:
                continue
            for bar, ids in sorted(vals.items()):
                for k in sorted(ids):
                    q = "-".join(bar if x == "*" else x for x in context)
                    local.append([screen, len(windows), " ".join(context), bar, k, fields[k][0]["cisi"],
                                  next(r["text"] for r in fields[k] if q in r["text"]),
                                  (cat.get(k) or {}).get("text_code", "")])
        groups = frames(data, flag)
        for key, group in sorted(groups.items()):
            if len(group) >= 2 or "136" in key:
                for sign, keys in sorted(group.items()):
                    varying.append([screen, " ".join(key), sign, len(keys), " ".join(map(str, sorted(keys)))])
        for n in sorted({len(q) for q in groups}):
            part = [v for q, v in groups.items() if len(q) == n]
            totals.append([screen, n, len(part), sum(len(v) > 1 for v in part),
                           sum("031" in v and "033" in v for v in part)])
    table("variation", "screen frame sign objects keys", varying)
    table("neighbors", "screen windows frame code key catalogue face other_export_first_field", local)
    table("totals", "screen length frames variable one_and_three", totals)
    print("Mass, spatial comparisons, catalogue links and bar substitutions checked.")


if __name__ == "__main__":
    main()
