"""Add studies 94–96 to a separate copy of the cumulative study 93 graph."""
import argparse
import csv
import gzip
import json
import sqlite3
from pathlib import Path

from boundaries import DEST, STUDIES, TARGET, read


def rows(folder, name):
    with (folder / (name + ".csv")).open(encoding="utf-8") as stream:
        yield from csv.DictReader(stream)


def append(folder, parent, out):
    fields, _, _ = read(folder)
    db = sqlite3.connect(":memory:")
    db.deserialize(gzip.decompress(parent.read_bytes()))
    added = set()

    def node(u, kind, **values):
        if u not in added:
            db.execute("insert into nodes values(?,?,?)", (u, kind, json.dumps(values)))
            added.add(u)
        return u

    def link(a, rel, b, **values):
        values["origin"] = a.split(":")[0]
        db.execute("insert into edges values(?,?,?,?)", (a, b, rel, json.dumps(values)))

    def record(key):
        key = int(key)
        u = "phase96:export:" + str(key)
        if u in added:
            return u
        meta = fields[key][0]
        node(u, "transcription_record", key=key, label=meta["cisi"], site=meta["site"],
             fields=[r["text"] for r in fields[key]])
        old = db.execute("select alias, raw_json from catalog where id=?", (key,)).fetchone()
        if old:
            alias, raw = old
            if (alias or "-") == meta["cisi"] and json.loads(raw)["site"] == meta["site"]:
                link(u, "catalogue_cross_reference", "artifact_record:" + str(key))
        return u

    for phase, path, tests in [
        (94, STUDIES / "094-sign-pair", ["results"]),
        (95, DEST[0], ["boundaries", "mergers", "companions"]),
        (96, DEST[1], ["cuts", "alternatives", "images", "pairs"]),
    ]:
        prefix = "phase" + str(phase) + ":"
        study = node(prefix + "study", "exploratory_study", path=str(path.relative_to(STUDIES.parent.parent)))
        for name in tests:
            for n, row in enumerate(rows(path, name)):
                u = node(prefix + name + str(n), "test_result", table=name, row=row)
                link(study, "reports", u)
                if "key" in row:
                    link(u, "records", record(row["key"]))
        if phase == 94:
            continue
        for item in rows(path, "objects"):
            link(study, "inspects", record(item["key"]))
        labels = {r["label"]: r["key"] for r in rows(path, "objects") if r["label"] != "-"}
        for n, row in enumerate(rows(path, "sources")):
            u = node(prefix + "source" + str(n), "source_observation", **row)
            link(study, "uses", u)
            label = row["subject"].split()[0]
            if label in labels:
                link(u, "concerns", record(labels[label]))
            if row["field_number"] == "11794":
                link(u, "concerns_field_number", node("phase96:Harappa11794", "excavation_identifier",
                                                      site="Harappa", excavation="11794"))
    for k in (236, 1166):
        link(record(k), "possible_same_object", "phase96:Harappa11794", status="disputed reading")
    for edge in rows(DEST[1], "exchanges"):
        a, b = edge["left"], edge["right"]
        d = node("phase96:design:" + a + " " + b, "four_sign_design", left=a, right=b,
                 squares=int(edge["squares"]))
        link(d, "has_observed_beginning", node("phase96:left:" + a, "left_pair", pair=a))
        link(d, "has_observed_ending", node("phase96:right:" + b, "right_pair", pair=b))
        for k in edge["keys"].split():
            link(d, "transcribed_on", record(k))
    link("phase96:study", "tests_division_of", "phase96:design:" + " ".join(TARGET))
    assert not db.execute("select 1 from edges e left join nodes a on a.id=e.src "
                          "left join nodes b on b.id=e.dst where a.id is null or b.id is null").fetchone()
    db.commit()
    assert db.execute("pragma integrity_check").fetchone()[0] == "ok"
    print("Added", len(added), "nodes.",
          db.execute("select count(*) from edges where src glob 'phase9[4-6]:*'").fetchone()[0],
          "new edges.")
    with out.open("xb") as f:
        f.write(gzip.compress(db.serialize(), compresslevel=6, mtime=0))
    db.close()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("data", type=Path)
    p.add_argument("parent", type=Path)
    p.add_argument("out", type=Path)
    args = p.parse_args()
    append(args.data, args.parent, args.out)
