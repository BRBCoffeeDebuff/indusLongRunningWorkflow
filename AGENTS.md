# Indus knowledge graph

The source of truth for the graph is the **Indus Writing** Neon project, branch **production**, database **indus_kg**, schema **kg**. Follow [the database workflow](graph/postgres.md).

- Read current records from Neon at the start of graph work. Treat SQLite, the offline viewer, local archives and CSVs as dated exports or proposed evidence. If Neon is unavailable, keep work as a separate proposal until the live state can be checked.
- Apply reviewed graph changes to Neon first. Preserve existing IDs, source rows, citations, conflicting readings and repeated edges. Prefer additive updates with provenance. Recheck affected records in the write transaction and stop on a conflict. Never replace live tables from a file or rebuild them from an older release.
- Export from a consistent read-only transaction, check all six public tables and review changes before publishing. Keep the previous verified release recoverable. Use a separate recovery database for restore tests.
- Review the [type registry](graph/schema/) when introducing new kinds or endpoint combinations. Keep its live definitions in Neon, preserve detailed labels and evidence modes, check for unmapped rows and verify the five registry tables alongside the six graph tables before publishing.
- Use the private Neon bucket `uploads` for permitted media. Link files to graph nodes in `kg.attachments`. Keep private papers, bucket credentials, signed URLs, personal data and restricted scans out of public releases. Keep external citations for material we cannot store.
