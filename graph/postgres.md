# Query the Indus graph in PostgreSQL

[Graph guide](README.md) · [Schema](postgres.sql) · [Import and verification script](../tools/postgres_graph.py)

The PostgreSQL copy uses the `kg` schema. It holds the same six tables as the [published SQLite snapshot](indus.sqlite.gz). The offline viewer continues to use its own copy. A new GitHub release does not update an existing database automatically.

[Egyptian and Tamil query examples](scripts/#query-the-links-in-postgresql) trace a match through two scripts.

## Explore a record

In the Neon SQL Editor, select the branch and database containing the graph. Run the following query to check the active database, snapshot date and row counts. Each row of `kg.manifest` identifies a source table at import time.

```sql
SELECT current_database(), table_name, row_count, loaded_at, sqlite_sha256
FROM kg.manifest
ORDER BY table_name;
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

## Reproduce in a new database

Use Python 3.11+ with SQLite serialization support and a UTF-8 PostgreSQL database. For Neon, configure `psql` with the direct connection for the intended database using a local service profile or the standard PostgreSQL environment variables. Keep passwords out of this repository. Confirm the database before importing. The script creates a fresh `kg` schema and stops if it already exists.

```sh
psql -X -c 'SELECT current_database(), current_user'
python3 tools/knowledge_graph.py
python3 tools/postgres_graph.py | psql -X -v ON_ERROR_STOP=1
```

The import runs in a transaction. Before commit it compares record counts and SHA-256 digests with the checked SQLite file. For a fresh comparison against the local release, run the read-only check below. All six rows should show `matches = t`.

```sh
python3 tools/postgres_graph.py --verify | psql -X -v ON_ERROR_STOP=1
```

For the digest, convert each field to text, preserve nulls, serialize each row as a compact UTF-8 JSON array beginning with the SQLite row ID, then append a newline. Hash the concatenated rows in row ID order. The archive checksum in `kg.manifest` can also be compared with [SHA256SUMS](SHA256SUMS).

## Append a new release

For a strictly additive release, use the exact previous compressed snapshot in a separate location. The importer checks every existing row against the prefix of the new file, locks the graph for writes, verifies the database against the old file and archives the earlier manifest in `kg.manifest_history`. It then appends the extra rows and checks all six tables before committing. The transaction stops if a historical row changes or moves. A revised or reordered release needs a fresh database.

```sh
python3 tools/postgres_graph.py --append-from ../previous.sqlite.gz | psql -X -v ON_ERROR_STOP=1
```
