# The live Indus graph in Neon

[Graph guide](README.md) · [Schema](postgres.sql) · [Import and verification script](../tools/postgres_graph.py)

**Neon is the source of truth.** The research team uses the Indus Writing project, production branch, database `indus_kg` and schema `kg`. GitHub hosts reports, code and dated public exports. The [SQLite snapshot](indus.sqlite.gz) and viewer can lag behind new work.

## Record a change

1. Confirm the database and production branch in the Neon console. Read the live nodes and both directions of their links before making a change. If access is unavailable, keep the evidence as an unpublished proposal.
2. Add reviewed evidence to Neon in a transaction. Include the source, date and method. Give new records stable IDs and unused positive `source_row` values. When allocating row numbers manually, serialize writers with a table lock before reading the maximum. Recheck the target rows inside the transaction. Preserve older readings and record a correction as a separate, sourced assertion.
3. Check the changed paths and citations, then export from the committed state. If other work intervenes, reconcile against Neon. Never replay an old archive over production.

```sql
SELECT current_database(), current_setting('neon.branch_id', true) AS branch_id;
```


[Egyptian and Tamil query examples](scripts/#query-the-links-in-postgresql) trace a match through two scripts.

## Explore by meaning or context

Use [the normalized views and examples](schema/) for analysis. `kg.entities` and `kg.relations` retain `detail_kind` and `source_row`. `kg.context_evidence` brings together cases, spatial units, documentary witnesses, claims and citations. `kg.context_terms` indexes original expressions and English glosses. `kg.nodes` and `kg.edges` remain the authoritative detailed records.

## Explore a record

In the Neon SQL Editor, select the branch and database containing the graph. Run the following query to check the active database, snapshot date and row counts. Each row of `kg.manifest` identifies a source table at import time. Treat these rows as historical provenance. Direct research edits can change live counts. The exporter calculates fresh hashes from the graph itself.

```sql
SELECT current_database(), table_name, row_count, loaded_at, sqlite_sha256
FROM kg.manifest
ORDER BY table_name;
```

**Trace both catalogue records for the same find.** [Study 145](../docs/studies/145-figures/) connects two divisions of the central marks on a single ivory rod to the excavation register. The links preserve both transcriptions and the three citations on the find.

```sql
SELECT e.dst, e.properties->>'central_codes' AS division,
       n.properties->>'text_code' AS field
FROM kg.edges e JOIN kg.nodes n ON n.id = e.dst
WHERE e.src = 'kg:find:MD:DK5081' AND e.kind = 'catalogued_as'
ORDER BY e.dst;
```

**Follow the signs on seal C-54.** The [Study 144 table](../docs/studies/144-gaps/editions.csv) gives the transcription. The query returns 842, 032, 031, 592, 031, 060 and 920. Both occurrences of 031 have their own positions.

```sql
SELECT neighbor_id, properties->>'field' AS field,
       (properties->>'line')::integer AS line,
       (properties->>'position')::integer AS position
FROM kg.neighbors
WHERE node_id = 'kg:record:64' AND kind = 'transcribed_sign'
ORDER BY field, line, position;
```

**Trace the visual comparisons for Indus 798.** The four results include a reference script and a row in the [shape comparison table](../docs/studies/100-comparison/matches.csv). The readings belong to those scripts. [Study 100](../docs/studies/100-comparison/) explains why we cannot transfer them to the Indus signs.

```sql
SELECT n.properties->>'reference' AS script, n.properties->>'name' AS label,
       (e.properties->>'rank')::integer AS rank,
       e.properties->>'cosine' AS similarity, e.properties->>'row' AS source_row
FROM kg.edges AS e JOIN kg.nodes AS n ON n.id = e.dst
WHERE e.src = 'Indus:798' AND e.kind = 'shape_comparison'
ORDER BY script, rank;
```

## How the tables fit together

- `kg.nodes` uses the original text IDs. Each `kg.edges` endpoint must reference a node. Indexes support searches by source, destination and relationship type.
- `kg.neighbors` presents incoming and outgoing links from the selected node's perspective. Use `kg.edges` to count stored links once.
- `kg.catalog`, `kg.occurrence`, `kg.anchors` and `kg.source` preserve the historical supporting data. Catalogue IDs and their references use text because the original includes one blank identifier. Sign codes retain leading zeroes.
- `source_row` in each imported table is the SQLite row ID for this snapshot. A CSV citation inside the JSON properties has its own row number. The JSON column preserves the original formatting for verification.

## Export from Neon

Use Python 3.11+ with SQLite serialization support. Configure `psql` for the direct production connection using a local PostgreSQL service profile or environment variables. Set `INDUS_NEON_BRANCH_ID` to the production branch ID verified in Neon. Keep credentials outside the repository. The [export tool](../tools/neon_export.py) writes only to a new directory.

Run this from the repository root in Bash with the intended reports checked out.

```sh
set -o pipefail
export PGCLIENTENCODING=UTF8
python3 tools/neon_export.py --sql |
  psql -X -qAt -v ON_ERROR_STOP=1 |
  python3 tools/neon_export.py --out ../indus-release
```

The SQL takes one repeatable-read, read-only snapshot. It sends the full count and SHA-256 of each public table and any rows beyond the last local row ID. The local SQLite archive saves transfer time. Every cached and incoming record is checked against the live digest before files are written. Missing rows, edits within the cached range, partial transfers or a wrong branch stop the release.

For a complete export from scratch, use `--full` on **both** Python commands. This also lets you investigate a changed historical record without overwriting any file. Review differences and access rights before publication. The private attachment registry and files are outside these six tables.

For clients using the Neon connector, run the statements from `queries(db)` in [the exporter](../tools/neon_export.py) in one SQL transaction starting with `SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY`. Preserve each returned `payload` line in order. Reject truncated results. Feed the stream to the same `--out` command. Use the direct connection for large exports.

Review the staged inventories, graph changes and citations. Keep the previous commit accessible. Only after review, copy the five staged files into `graph/` and run the following checks. Re-export if the live comparison reports any difference. The comparison returns six rows, each with `matches = t`.

```sh
python3 tools/knowledge_graph.py
python3 -m unittest discover -s tools
python3 tools/postgres_graph.py --verify | psql -X -v ON_ERROR_STOP=1
python3 tools/graph_schema.py | psql -X -v ON_ERROR_STOP=1
```

The digest covers each field as text with nulls preserved. Each row is a compact UTF-8 JSON array starting with the SQLite row ID followed by the column values, then a newline. Rows are hashed in source order.

The last command verifies five live vocabulary tables against the registry CSVs. Require five true results and an empty `kg.unmapped_types` queue. For a connector export, include `graph_schema.verification()` in the same read-only transaction and retain its results separately from the six-table payload stream. If registry rows changed in Neon, export their fields as UTF-8 CSV using the existing headers and key order. Check the new hashes before rebuilding the viewer. The local audit also rejects unreviewed types.

## Link photographs and papers

Keep a public citation and any permissible description on the graph node. Use the private `uploads` bucket on the same Neon branch for material we have permission to store. The [attachment registry](attachments.sql) holds private links to existing node IDs. It can link one file to multiple records.

1. Compute the file's SHA-256 and byte length. Use the object key `evidence/sha256/<lowercase-hex-digest>`. Check for a matching object before upload. Preserve earlier versions under their own hashes.
2. Verify the stored content, then record the node ID, hash, media type, byte count, citation and rights note in `kg.attachments`. The database derives the object key. If linking fails, reconcile the uploaded object before retrying.
3. For authorized readers, generate a short-lived signed URL when needed. Keep the URL and credentials out of node properties, papers, GitHub and logs. Where copying is restricted, retain the source citation alone.

```sql
SELECT bucket, object_key, media_type, byte_count, citation, rights_note
FROM kg.attachments WHERE node_id = 'artifact_record:1273';
```

## Recovery

A public export covers six tables. It omits private attachment metadata, object bytes and database administration history. Keep protected database backups and object copies for recovery of that material. Check current Neon retention before relying on point-in-time recovery. Rehearse restoration on an isolated branch or database and compare with the live graph before deciding how to reconcile any differences.

For a clean recovery database with a different name, the following command restores the public release in a transaction. The importer checks all six digests before commit. Its default mode is read-only verification. Write modes refuse the canonical database name.

```sh
python3 tools/postgres_graph.py --restore | psql -X -v ON_ERROR_STOP=1
python3 tools/graph_schema.py --install-recovery | psql -X -v ON_ERROR_STOP=1
python3 tools/graph_schema.py | psql -X -v ON_ERROR_STOP=1
```

The legacy `--append-from` option supports testing an additive upgrade in an isolated recovery database only. A local refresh or SQL restore must never be used to update the production graph.
