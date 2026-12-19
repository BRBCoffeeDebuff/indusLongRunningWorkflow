"""Assemble the Sumerian reference side of the single visual comparison."""
import argparse
import csv
import hashlib
import io
import re
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

from accounts import check_archive
from recount import STUDIES

OUT = STUDIES / "100-comparison"


def verify(name, header, rows, write):
    stream = io.StringIO()
    table = csv.writer(stream, lineterminator="\n")
    table.writerow(header.split())
    table.writerows(rows)
    path = OUT / (name+".csv")
    if write:
        path.write_text(stream.getvalue(), encoding="utf-8")
    if stream.getvalue() != path.read_text(encoding="utf-8"):
        raise ValueError(f"Check {name}")
    print("Verified", name)


def verified_input(path):
    with (OUT/"sources.csv").open(encoding="utf-8") as src:
        item = next(r for r in csv.DictReader(src) if r["file"] == path.name)
    if hashlib.sha256(path.read_bytes()).hexdigest() != item["sha256"]:
        raise ValueError(f"Check {path}")


def values(path):
    verified_input(path)
    signs = defaultdict(set)
    for block in re.split(r"^@sign\s+", path.read_text(encoding="utf-8"), flags=re.M)[1:]:
        sign = block.splitlines()[0]
        main = re.split(r"^@(?:form|end|sign-)", block, flags=re.M)[0]
        glyph = re.search(r"^@ucun[ \t]+([\U00012000-\U000123ff])[ \t]*$", main, re.M)
        oid = re.search(r"^@oid[ \t]+(o[0-9]+)", main, re.M)
        if not glyph or not oid:
            continue
        for val in re.findall(r"^@v[ \t]+([a-zšŋḫṣṭ₀-₉]+)[ \t]*$", main, re.M):
            key = val.translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉ŋḫ", "0123456789gh")).replace("š", "sz")
            # Omit eng readings to avoid collapsing g and g~.
            if "ŋ" in val:
                continue
            signs[key].add((glyph[1], sign, oid[1], val))
    return {k: next(iter(v)) for k, v in signs.items() if len(v) == 1}


def glossary(path, signs):
    check_archive(path)
    frequencies = Counter()
    examples = {}
    with zipfile.ZipFile(path) as z:
        for name in sorted(z.namelist()):
            if "/annotated/morph/" not in name or not name.endswith(".conll"):
                continue
            for row in z.read(name).decode("utf-8").splitlines():
                parts = row.split("\t")
                if len(parts) < 4 or parts[0] not in signs or parts[2] not in ("N", "V", "AJ"):
                    continue
                m = re.fullmatch(r"([a-z0-9]+)\[([A-Za-z][A-Za-z /'-]*)\]", parts[1])
                if not m or m[1] != parts[0]:
                    continue
                code = (*signs[parts[0]], parts[0], m[2])
                frequencies[code] += 1
                examples.setdefault(code, Path(name).stem)
    for code, n in sorted(frequencies.items(), key=lambda v: (-v[1], v[0])):
        if n >= 5:
            yield [*code, n, examples[code]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("archive", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    signs = values(args.folder/"ogsl.asl")
    rows = list(glossary(args.archive, signs))
    verify("readings", "glyph sign oid value atf gloss occurrences example", rows, args.write)
    print(len(rows), "glosses for", len({r[0] for r in rows}), "distinct glyphs")


if __name__ == "__main__":
    main()
