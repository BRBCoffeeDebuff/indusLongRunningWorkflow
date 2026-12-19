"""Reproduce the readable Ur III grain comparison in Study 93 from pinned ATF."""
import argparse
import hashlib
import re
import zipfile
from collections import defaultdict
from pathlib import Path

from baseline import verify

SHA = "12889b36d9fe804454dc1806d31d068a9d81f73b68353c760c10a1ad2d9286a0"


def check_archive(path):
    h = hashlib.sha256()
    with path.open("rb") as src:
        for block in iter(lambda: src.read(1024*1024), b""):
            h.update(block)
    if h.hexdigest() != SHA:
        raise ValueError("Unexpected Ur III corpus. See docs/baseline.md")


def people(text):
    m = re.fullmatch(r"(?:(\d+)\(u\))?(?:( la2)? ?(\d+)\(disz\))?", text)
    if not m:
        return None
    tens, minus, units = m.groups()
    if minus and not tens:
        return None
    total = 10 * int(tens or 0) + (-1 if minus else 1)*int(units or 0)
    return total if total > 0 else None


def grain(text, total=False):
    if total:
        if not re.search(r" (?:sze )?gur(?: lugal)?$", text):
            return None
        text = re.sub(r" (?:sze )?gur(?: lugal)?$", "", text)
    else:
        for suffix in ("-ta", " lugal", " sze"):
            text = text.removesuffix(suffix)
    m = re.fullmatch(r"(?:(\d+)\(asz\) ?)?(?:(\d+)\(barig\) ?)?(?:(\d+)\(ban2\) ?)?"
                     r"(?:(\d+)\(disz\) sila3)?", text)
    if not m or (not total and m[1]):
        return None
    return sum(int(u or 0)*v for u, v in zip(m.groups(), [300, 60, 10, 1])) or None


def item(text):
    m = re.fullmatch(r"(.+?) (gurusz|geme2|dumu)(?: szu-gi4)? (.*)", text)
    if m:
        n, rate = people(m[1]), grain(m[3])
        if n and rate:
            return n, m[2], rate


def records(path):
    seen = set()
    with zipfile.ZipFile(path) as z:
        for name in sorted(z.namelist()):
            if not name.endswith(".atf"):
                continue
            t = z.read(name).decode().split("@seal")[0]
            if "#atf: lang sux" not in t or "@tablet" not in t:
                continue
            lines = [s.split(" ", 1)[1] for s in t.splitlines() if re.match(r"^\d+\. ", s)]
            m = next((j for j, s in enumerate(lines) if s.startswith("sze-bi ") and "gur" in s), None)
            if not m or not re.search(r"\b(gurus[z]|geme2)\b", " ".join(lines[:m])):
                continue
            total = grain(lines[m][7:], True)
            items = tuple(map(item, lines[:m]))
            if not total or not all(items):
                continue
            code = t.split()[0][1:]
            pred = sum(n*r for n, _, r in items)
            yield [code, m, int(items not in seen), " + ".join(f"{n} × {r}" for n, _, r in items),
                   pred, total, int(pred == total), "https://cdli.earth/artifacts/"+code[1:],
                   sum(r for _, _, r in items)]
            seen.add(items)


def results(rows):
    for distinct in (False, True):
        for subset in ("all", "one", "multiple"):
            eligible = [q for q in rows if (not distinct or q[2]) and
                        (subset == "all" or (subset == "one") == (q[1] == 1))]
            groups = defaultdict(list)
            for q in eligible:
                groups[q[1]].append(q)
            usable = [q for q in eligible if len(groups[q[1]]) > 1]
            different = sum(sum(u[5] == q[4] for u in groups[q[1]] if u is not q)
                            / (len(groups[q[1]])-1) for q in usable)
            yield ["distinct_inputs" if distinct else "records", subset, len(eligible),
                   sum(q[6] for q in eligible), sum(q[8] == q[5] for q in eligible),
                   len(usable), sum(q[6] for q in usable), round(different, 4)]


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("archive", type=Path)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    check_archive(args.archive)
    rows = list(records(args.archive))
    verify("accounts", "cdli rows first products prediction recorded agrees link",
           (r[:8] for r in rows), args.write)
    verify("grain_test", "unit subset n exact sum_rates comparable comparable_exact different_record_expected",
           results(rows), args.write)


if __name__ == "__main__":
    main()
