"""Produce an offline browser for study 96 from the checked four-sign graph."""
import argparse
import csv
import io
import json
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
from pathlib import Path

from boundaries import DEST, read


def build(folder):
    fields, cat, _ = read(folder)

    def rows(path):
        with path.open(encoding="utf-8") as f:
            return list(csv.DictReader(f))

    edges = rows(DEST[1] / "exchanges.csv")
    links = {r["subject"]: r["url"] for d in DEST for r in rows(d / "sources.csv")}
    for r in rows(DEST[1].parent / "097-exchanges" / "sources.csv"):
        if r["subject"] in {"M-1687", "M-1697", "M-1148", "H-54"}:
            links[r["subject"]] = r["url"]
    records = {}
    designs = {}
    for e in edges:
        ids = e["keys"].split()
        designs[e["left"] + " " + e["right"]] = [ids, int(e["squares"])]
        for key in ids:
            row = fields[int(key)][0]
            title = row["cisi"].strip()
            if not title or title == "-":
                title = "Key " + key
                if key == "4260":
                    title = cat[int(key)]["id_no"]
            url = links.get(title, "")
            if not url.startswith("https://"):
                url = ""
            records[key] = [title, row["site"], row["type"], row["condition"], url]
    data = json.dumps([designs, records], ensure_ascii=False, separators=(",", ":"))
    layout = Path(__file__).with_name("compare.template.html").read_text(encoding="utf-8")
    return layout.replace("/*GRAPH*/", data.replace("<", r"\u003c"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    path = DEST[1].parents[1] / "compare.html"
    result = build(args.data)
    archive = path.with_name("indus-comparison.zip")
    if args.write:
        path.write_text(result, encoding="utf-8")
        info = ZipInfo("compare.html", date_time=(2026, 1, 1, 0, 0, 0))
        info.external_attr = 0o100644 << 16
        buf = io.BytesIO()
        with ZipFile(buf, "w") as z:
            z.writestr(info, result.encode(), compress_type=ZIP_DEFLATED)
        archive.write_bytes(buf.getvalue())
    if path.read_text(encoding="utf-8") != result:
        raise ValueError(f"Mismatch in {path}")
    with ZipFile(archive) as z:
        if z.namelist() != ["compare.html"] or z.read("compare.html") != result.encode():
            raise ValueError(f"Mismatch in {archive}")
    print("Wrote" if args.write else "Verified", path.name, "and", archive.name)
