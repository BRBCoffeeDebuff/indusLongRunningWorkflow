"""Check study 96 by independently constructing complete exchanges with a SQL join."""
import argparse
import csv
import re
import sqlite3
from collections import defaultdict
from pathlib import Path


def verify(source):
    edges = defaultdict(set)
    with source.open(encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            key = int(row["id"].partition(".")[0])
            if key in {6000, 236, 1166} or row["complete"] != "Y":
                continue
            if not re.fullmatch(r"\+\d{3}(-\d{3}){3}\+", row["text"]):
                continue
            signs = row["text"][1:-1].split("-")
            if set(signs) & {"000", "999"}:
                continue
            edges[" ".join(signs[:2]), " ".join(signs[2:])].add(key)
    assert len(edges) == 378
    db = sqlite3.connect(":memory:")
    db.execute("create table e(a,b,primary key(a,b))")
    db.executemany("insert into e values (?,?)", edges)
    counts = dict(db.execute("""
        select t.a || ' ' || t.b, count(*) from e t
        join e n on t.a = n.a and t.b != n.b
        join e m on t.b = m.b and t.a != m.a
        join e q on q.a = m.a and q.b = n.b
        group by t.a, t.b
    """))
    db.close()
    assert len(counts) == 32 and sum(counts.values()) == 96
    seen = set()
    table = Path(__file__).resolve().parents[1] / "docs/studies/096-two-parts/exchanges.csv"
    with table.open(encoding="utf-8") as f:
        for row in csv.DictReader(f):
            pair = (row["left"], row["right"])
            assert pair not in seen
            seen.add(pair)
            assert set(map(int, row["keys"].split())) == edges[pair]
            assert int(row["squares"]) == counts.get(" ".join(pair), 0)
    assert set(edges) == seen
    print(len(edges), "designs,", len(counts), "participating in", sum(counts.values()) // 4, "squares")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    verify(parser.parse_args().csv)
