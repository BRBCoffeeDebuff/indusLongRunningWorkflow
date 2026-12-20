# Read an inventory without mixing site groups

[Study and counts](README.md) · [Site profiles](coverage.csv) · [Source register](sources.csv) · [Source aliases](matches.csv) · [Row layouts](columns.csv)

## Read locally

Use a checkout of this revision, Python 3.12 and the [verified graph export](../../../graph/). The default process exposes only development sites. Select the test group explicitly in a separate process. Omit `--site` to list profiles, optionally filtered by region. Use `--offset` to advance by ten records. The following examples use development data.

```sh
python3 tools/inventory_access.py --region Iraq
python3 tools/inventory_access.py --site N3305 --collection cdli --room-only --query Raum
python3 tools/inventory_access.py --site N3305 --edition P000001
python3 tools/inventory_access.py --site I19 --collection indus
python3 tools/inventory_access.py --site N1190 --collection reports
```

For a read-only MCP client, install `mcp==1.29.0` and launch the [server](../../../tools/inventory_access.py) with `python3 tools/inventory_access.py --mcp`. Configure the absolute Python and script paths in the client. To access a single approved test set in isolation, use an independent client with `--partition holdout --mcp`. Do not expose both servers to a discovery agent.

| Tool | Example | Scope |
| --- | --- | --- |
| `site_coverage` | `region="Iraq"` | Ten matching profiles with review effort and separate inventory counts. |
| `site_records` | `site_id="N3305", collection="cdli", query="P000001"` | Catalogue details, excavation number when supplied, citations and stable source ID. |
| `cdli_text` | `site_id="N3305", pid="P000001"` | Original public ATF edition with source and number of entries. Page by character offset. |

The site tools take a record offset. Room filtering checks literal terms in context fields. Indus compound room/grid labels remain visible in the unfiltered rows. The tests exercise both servers. `python3 tools/check_inventory_mcp.py` checks that the clients cannot retrieve the opposite cohort through a site query or a text lookup. Public files remain readable to anyone with the checkout. This is a workflow boundary, not a security control.

## Read in Neon

Production schema `kg` contains the profiles, exact IDs, metadata, source qualifications and edition availability. The rendered ATF files are derived from these ID sets and a pinned external edition. Direct `case_inventory` links start at the existing archaeological cases. `inventory_basis` returns to the underlying site evidence. `supplement` leads to numbered catalogue sections. `reference_source` supplies their citations. A section is an efficient storage unit with explicit column names. Its rows do not share a context merely because they share a section.

Compare coverage without examining test answers.

```sql
SELECT properties->>'split' AS partition, count(*) AS sites,
       sum((properties->>'cdli_ids')::int) AS catalogue_ids,
       sum((properties->>'cdli_atf')::int) AS edition_ids,
       count(*) FILTER (WHERE (properties->>'literal_room_strings')::int>0) AS room_sites
FROM kg.nodes
WHERE id LIKE 'kg:inventory:152:%'
GROUP BY 1 ORDER BY 1;
```

Expand a single development ID. Group members have the same selected metadata fields. Every ID remains distinct.

```sql
SELECT n.id, r->>0 AS place, r->>1 AS object_type, r->>3 AS period,
       r->>4 AS language, r->>5 AS genre, r->>6 AS edition_status,
       r->>7 AS square, r->>8 AS findspot, r->>9 AS qualification,
       'P' || lpad(k,6,'0') AS cdli
FROM kg.nodes n
CROSS JOIN LATERAL json_array_elements(n.properties->'records') AS x(r)
CROSS JOIN LATERAL json_array_elements_text(r->10) AS y(k)
WHERE n.id LIKE 'kg:rows:152:N3305:cdli:%'
  AND n.properties->>'split'='development' AND k='1';
```

## What the rows encode

Each compressed JSON Lines file has one line per site, with `site_id`, `split` and `records` indexed by collection. Decode each array using [columns.csv](columns.csv). Missing collections have no match in the pass. All dates, plant rows and Egyptian summaries can be rejoined to [Study 150](../150-sites/) by site and DateID, row number or site respectively. The CDLI catalogue and Met were searched without a Bronze Age date filter. Filter the actual record before asserting contemporaneity.

* **CDLI** uses the exact 2022 place strings after trimming white space and a trailing comma. `uncertain (mod. …)` and question marks survive. Keep geographic uncertainty distinct from uncertainty about the ancient name. `pids` lists integer identifiers. Render as P plus six digits. Field numbers in `excavation` join by site and P-number. `lines` means a numbered-line heuristic fired, `entry` just a header without detected numbered lines and `unindexed` no matching regular P-header. `_multiple` preserves repeated entries. A line match does not guarantee legibility, reading, language or translation.
* **Indus** retains each matched original field, including fragments and one-sign entries. The integer before the decimal groups catalogue fields. Check original rows in [the pinned file](../../../data/inscriptions.csv). Catalogue numbers are identifiers. Do not import the source's proposed translations.
* **Met** uses the Egyptian Art and Ancient West Asian Art departments. Exact subregion or locale matches include uncertain and mixed geographic statements. The retained geography qualifier must be checked before making a find claim. A keyword in an object name or title flags a possible inscription, including terms like papyrus which can yield false positives. The museum link opens the actual record.
* **Context** records preserve raw descriptions. The room count is a count of distinct strings with room or chamber terms across the inventory, including multilingual terms, not the number of physical rooms. A missing string is unreported in this index. Keep scientific samples distinct from artifacts.
* **Profiles** are a first-pass screen. `indexed` for artifacts means a catalogue match. For writing it means a matched field or an edition header. `lead` can be a contextual indicator, title, catalogue match lacking text, sample, or category. The trade, economy, weights, seals and artifact keyword rules in [the source](../../../tools/inventory_graph.py) are search heuristics. They do not resolve function. Chronology is indexed at site level at minimum. Disagreements require separate review.

## Rebuild and audit

The source [fetcher](../../../tools/inventory_sources.py) verifies SHA-256 against the public Git LFS objects. It needs about 583 MB of downloads and reads data only. Supply the three verified `sites.json`, `site_periods.json` and `site_categories.json` files from the [Study 150 cache](../150-sites/input.csv). The [rebuild](../../../tools/inventory_register.py) compares against the shipped inventories. The common collector does not branch by group. The frozen partition is applied when writing the two files. Manual crosswalks and published passages are editorial inputs. No assessment of publication completeness is implied.

```sh
python3 tools/inventory_sources.py /tmp/indus150
python3 tools/inventory_register.py /tmp/indus150
python3 tools/inventory_graph.py
python3 -m unittest discover -s tools -p test_inventory.py
python3 tools/check_inventory_mcp.py
```

To regenerate the two ATF extracts from the external public edition, use new output paths. These commands require the [CDLI text release](https://github.com/cdli-gh/data) and use the inventory's P-numbers. Numeric headers of different lengths and headers with extra whitespace terminate the preceding record. `& blank space` is preserved as a textual annotation.

```sh
python3 tools/inventory_access.py --editions-to /tmp/development.atf.gz
python3 tools/inventory_access.py --partition holdout --editions-to /tmp/holdout.atf.gz
```

Compare the uncompressed digests to `ATF` in [inventory_access.py](../../../tools/inventory_access.py). The archive test verifies that every header belongs to exactly one partition. Cross-editions, fragments of a shared artifact, repeated documents and related sign families can have different IDs and still require a manual leakage review.
