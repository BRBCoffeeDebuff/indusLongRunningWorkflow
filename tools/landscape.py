"""Study 122. Compare relief around Harappa, Mohenjo-daro and an upriver viewpoint."""
import argparse
import csv
import gzip
import hashlib
import io
from math import cos, radians
from pathlib import Path
from struct import unpack_from
from urllib.request import urlopen

from boundaries import GOOD, STUDIES, read

OUT = STUDIES / "122-landscape"
BASE = "https://s3.amazonaws.com/elevation-tiles-prod/skadi/"
# Vats (1940), UNESCO and the camera coordinates of the Chamba photo.
SITES = [
    ("Harappa", 30+38/60, 72+52/60, "374c7b5a5e934c2a956b4ef7911ad4ead97db998c174755d9993a7f85a443a46"),
    ("Mohenjo-daro", 27+19/60+45/3600, 68+8/60+20/3600, "5a86171440c77d8492bfb04e0a4b29ad6da04485e399d95eae1c43775ab8aed2"),
    ("Chamba", 32.554950, 76.125653, "01b48d40369f394cb960ede11fff9bf895d810fc0922b625555d0bd82d156e30"),
]
SIDE = 3601
PARTNERS = ("503", "495", "350", "510")


def samples():
    for east in range(-10000, 10001, 250):
        for north in range(-10000, 10001, 250):
            if east**2+north**2 <= 10000**2:
                yield east, north


def pixel(lat, lon, east, north):
    """Nearest one-second sample with a local tangent-plane approximation."""
    y = lat + north / 111195
    x = lon + east / (111195 * cos(radians(lat)))
    i, j = round((int(lat)+1-y)*3600), round((x-int(lon))*3600)
    if not (0 <= i < SIDE and 0 <= j < SIDE):
        raise ValueError("Offset outside tile")
    return i, j


def raw_grid():
    for name, lat, lon, expected in SITES:
        band = f"N{int(lat):02}"
        with urlopen(f"{BASE}{band}/{band}E{int(lon):03}.hgt.gz", timeout=90) as response:
            raw = gzip.decompress(response.read())
        if len(raw) != 2*SIDE**2 or hashlib.sha256(raw).hexdigest() != expected:
            raise ValueError(f"Check the terrain source for {name}")
        for east, north in samples():
            i, j = pixel(lat, lon, east, north)
            yield name, east, north, unpack_from(">h", raw, 2*(i*SIDE+j))[0]


def relief(rows):
    grid = {}
    for name, x, y, z in rows:
        if (name, x, y) in grid or z == -32768:
            raise ValueError("Repeated point or missing elevation")
        grid[name, x, y] = z
    if len(grid) != len(SITES)*len(list(samples())):
        raise ValueError("Wrong number of terrain points")
    for name, *_ in SITES:
        for radius in (2000, 5000, 10000):
            h = sorted(grid[name, x, y] for x, y in samples() if x*x+y*y <= radius**2)
            # Nearest sample rank, using zero-based indexing, no interpolation.
            low, mid, high = (h[round(f*(len(h)-1))] for f in (.05, .50, .95))
            yield name, radius, len(h), min(h), low, mid, high, max(h), high-low


def marks(fields, clean):
    for line, key, site, medium, grade in clean:
        for i, code in enumerate(line):
            following = line[i+1] if i+1 < len(line) else ""
            if code in {"460", "461", "462", "463", "697"} or (code == "615" and following in PARTNERS):
                yield (key, fields[key][0]["cisi"], site, medium, grade, " ".join(line),
                       i+1, line[i-1] if i else "", code, following)


def contrasts(clean):
    """Tally exact strings, allowing only adjacency in the printed digital order."""
    for grade in ("all", "fair"):
        for forms in (("460", "463"), ("615",)):
            for after in PARTNERS:
                found = [(q, k, site) for q, k, site, _, g in clean
                         if (grade == "all" or g in GOOD) and
                         any(a in forms and b == after for a, b in zip(q, q[1:]))]
                yield (grade, " ".join(forms), after, len({q for q, _, _ in found}),
                       len({k for _, k, _ in found}), " | ".join(sorted({s for _, _, s in found})),
                       " ".join(map(str, sorted({k for _, k, _ in found}))))


def table(name, header, records, write):
    path = OUT / (name + ".csv")
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\n")
    writer.writerow(header.split())
    data = sorted(records)
    writer.writerows(data)
    expected = buf.getvalue().encode()
    if write:
        path.write_bytes(expected)
    if expected != path.read_bytes():
        raise ValueError(f"Difference in {path}")
    print(name, len(data))


def run(folder, refresh=False, write=False):
    fields, _, clean = read(folder)
    if refresh:
        grid = list(raw_grid())
    else:
        with (OUT / "grid.csv").open() as stream:
            rows = csv.reader(stream)
            next(rows)
            grid = [(n, int(x), int(y), int(z)) for n, x, y, z in rows]
    summary = list(relief(grid))
    table("grid", "site east_m north_m elevation_m", grid, write and refresh)
    table("relief", "site radius_m points min_m p05_m p50_m p95_m max_m span90_m", summary, write)
    table("contrasts", "grade first second designs keys sites ids", contrasts(clean), write)
    table("marks", "key label site medium grade line position previous code next", marks(fields, clean), write)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--refresh", action="store_true", help="Verify terrain against the public Mapzen tiles")
    p.add_argument("--write", action="store_true", help="Regenerate tables. Replacing grid.csv requires --refresh")
    args = p.parse_args()
    run(args.folder, args.refresh, args.write)
