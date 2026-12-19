"""Build a public viewer with links only, or a private offline copy using verified scans."""
import argparse
import base64
import csv
import hashlib
import io
import json
import urllib.request
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

DOCS = Path(__file__).resolve().parents[1] / "docs"
STUDY = DOCS / "studies/099-size"


def records(table):
    with (STUDY / (table+".csv")).open(encoding="utf-8") as src:
        return list(csv.DictReader(src))


def embed(folder, scans):
    folder.mkdir(exist_ok=True, parents=True)
    for scan in scans:
        target = folder / (scan["scan"] + ".jpg")
        if target.exists():
            payload = target.read_bytes()
        else:
            with urllib.request.urlopen(scan["url"], timeout=100) as result:
                payload = result.read()
        if hashlib.sha256(payload).hexdigest() != scan["sha256"]:
            raise ValueError(f"Unexpected image content for {target}. Check scans.csv.")
        if not target.exists():
            target.write_bytes(payload)
        scan["image"] = "data:image/jpeg;base64," + base64.b64encode(payload).decode("ascii")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    options = p.add_mutually_exclusive_group()
    options.add_argument("--write", action="store_true")
    options.add_argument("--offline", type=Path, metavar="FOLDER")
    args = p.parse_args()
    data = {k: records(k) for k in ("scans", "windows", "alignment")}
    data["alignment"] = [r for r in data["alignment"] if r["radius"] == "0.8"]
    if args.offline:
        embed(args.offline, data["scans"])
    packed = json.dumps(data, separators=(",", ":")).replace("<", "\\u003c")
    page = Path(__file__).with_name("plates.html").read_text().replace("__DATA__", packed)
    page = page.replace("__SCHEMATIC__", (DOCS / "figures/mound-f.svg").read_text())
    if args.offline:
        dest = args.offline / "compare-offline.html"
        dest.write_text(page, encoding="utf-8")
        print("Saved", dest)
        return
    bundle = io.BytesIO()
    with ZipFile(bundle, "w") as z:
        info = ZipInfo("compare-plates.html")
        info.compress_type = ZIP_DEFLATED
        z.writestr(info, page)
    dest = DOCS / "plate-viewer.zip"
    if args.write:
        dest.write_bytes(bundle.getvalue())
    with ZipFile(dest) as z:
        assert z.namelist() == ["compare-plates.html"]
        assert z.read(z.namelist()[0]) == page.encode()
    print("Verified plate-viewer.zip")


if __name__ == "__main__":
    main()
