# Indus knowledge graph

[Download the offline viewer · ZIP](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/graph/explore.zip) · [Download SQLite · gzip](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/graph/indus.sqlite.gz) · [PostgreSQL and Neon](postgres.md) · [Project overview](../README.md)

**Extract the ZIP and open `Indus graph.html` in a browser.** Search and exploration work offline. Links to reports, tables and external sources need internet access. The file `viewer.html` in this folder is the build template.

**The live graph is maintained in Neon.** This GitHub snapshot and viewer are dated exports. See [how to check a release against Neon](postgres.md).

The snapshot contains **54,913 nodes and 175,328 links**. It preserves the historical research graph through Study 96 and adds an index of all 63 reports from Studies 93–155, 672 CSV tables and 2,167 source entries. Browse [node counts](nodes-by-kind.csv) and [link counts](edges-by-kind.csv) directly on GitHub.

## Ask a question

The [evidence search pilot](search/) provides a command-line tool and read-only MCP server. Try `python3 tools/evidence_search.py --exact H-2186` from the repository root. The optional multilingual model runs locally. See [rankings](search/ranks.csv) and [Neon timing results](search/timing.json) for the development-only comparison.

## Try fourteen paths

The [type registry](schema/) groups the detailed labels under 28 entity types and 39 relationships. The dropdown filters these relationships. Each expandable line shows the original link label and evidence mode. Use the connection filter to find either name. The offline viewer and Neon use the same mapping.

Choose a starting point or search by label, sign number, study number or node ID. Select a connected card to move to it. The arrows show the direction of the stored link. Use the dropdown to choose a relationship and expand the corresponding line below the diagram to inspect its evidence. **Back** restores the previous filters.

| Start | Follow | What to check |
|---|---|---|
| **Fish, strokes and storage** | Start at `kg:hypothesis:155:pair` or `kg:hypothesis:155:storage`. Follow a result to the seals or to H-1986 and the later barley bin. | [Study 155](../docs/studies/155-environment/) tests the two readings of a group against a neighbouring sign and the excavation context. |
| **Proposed value of six** | Open `kg:hypothesis:154:six` and follow the result to H-904, H-930 and M-511. Try `kg:hypothesis:154:control` for the 33 Ur III accounts. | [Study 154](../docs/studies/154-totals/) compares the equations with a disputed count. |
| **Two finds in Room 2** | Open `kg:evidence:153:H-2186`. Compare the two proposed divisions and follow the link to H-1681. Open `kg:hypothesis:153:grain` for the readable controls. | [Study 153](../docs/studies/153-grain/) keeps the gap on H-1681 and links two candidates. |
| **Inventory by site** | Open `kg:inventory:152:N3305` and follow `supplement` to a catalogue section. The columns name the fields in each row. | [Study 152](../docs/studies/152-inventories/) has the same inventory structure for all 332 sites. Use [the query tools](../docs/studies/152-inventories/access.md) to look up P-numbers and editions. |
| **Evidence and inference** | Search for `kg:evidence:151:b12`. Follow the two observations and compare their source locators. | [Study 151](../docs/studies/151-evidence/) adds 232 coverage profiles, nine targeted reviews, [SQL and read-only MCP access](../docs/studies/151-evidence/access.md). |
| **332 sites** | Choose **subject** and filter connections by region. Open an annotation and expand the source records. Search for `P-2060` or `kg:evidence:150:gold`. | [Study 150](../docs/studies/150-sites/) keeps 100 reserved sites hidden from navigation and search by default. The checkbox reveals them. The full public archive includes both groups. |
| **Room 43** | Find `kg:unit:HR43` and follow links to the two seals and their find reports. Try `kg:claim:147:animal` for the elephant series. | [Study 147](../docs/studies/147-crossing/) checks conflicting depths and compares the animal faces. |
| **Site contexts** | Choose **subject** and select a site case. Choose **annotation** for its observations. Try `kg:topic:barley` or search `bira ekmeği`. | [Study 146](../docs/studies/146-context/) distinguishes food recorded as an obligation, an allocation and a physical offering. |
| **DK 5081** | Select the ivory rod and follow both **catalogued as** links. Follow **subject** (`concerns_find`) back to the two claims. | [Study 145](../docs/studies/145-figures/) explains why one reading has 122 and the other has 095 and 550. The diamond at the damaged end remains a proposal. |
| **Egyptian W021** | Follow **reference equivalent** (`unicode_entry`) for the documented Egyptian function. Follow **resemblance** (`visual_candidate`) back to Indus 798. | [Check what the wine jars mean in Egyptian](scripts/) and compare the other two Egyptian candidates. |
| **Tamil match** | Follow Indus 311 to Old Tamil RRA, then follow **reference equivalent** (`tamil_counterpart`) to ற. | [Inspect the 19 visual candidates and reflection control](scripts/). |
| **Disc H-248** | Select the H-248 transcription record under **cross reference**. Look at the two fields, then follow **transcribed sign** to 798. | The disc has seven signs on one face and two codes on the other. Compare the [order test](../docs/studies/093-discs/) with the four **resemblance** links labelled `shape_comparison` on 798. The readings *ka* and *še* (barley) belong to the comparison scripts. [Study 100](../docs/studies/100-comparison/) tests what those resemblances predict. |
| **Landscape** | Filter connections for `sources`, select the table and follow **documentation** (`lists_reference`). | Open the photograph URL and read the observation. [Study 122](../docs/studies/122-landscape/) compares trees, rivers and relief with the goblet markings. A modern view alone cannot establish the ancient setting. |
| **Stroke groups** | Filter for `editions`, select the table, then choose **publication** (`mentions_record`) and C-54. | The [first data row](../docs/studies/144-gaps/editions.csv) records a seal from Chanhu-daro. Two occurrences of 031 occupy positions 3 and 5. Expand each link to see the difference. |

```mermaid
flowchart LR
    S["Study 144"] -->|publishes| T["editions.csv"]
    T -->|mentions_record| C["Seal C-54"]
    C -->|"transcribed_sign · position 3"| A["Indus 031"]
    C -->|"transcribed_sign · position 5"| A
    C -->|"transcribed_sign · position 2"| B["Indus 032"]
```

## Reading the evidence

- **Historical records.** All 45,444 nodes and 130,812 links in the Study 96 snapshot retain their original identifiers and properties. These include candidates, rejected hypotheses, earlier catalogue readings and comparisons with other systems. Check the [research history](../docs/history.md) and [later findings](../docs/progress.md) for revisions. A catalogue entry and a transcription of that entry can refer to the same find. Counting nodes will overstate the number of objects.
- **Repository links.** IDs added by the original repository builder begin with `kg:`. Its links carry `"origin":"repository"`. Each report links to its CSV files. Each `sources.csv` row has its own reference node, so repeated citations and unavailable sources remain visible. These are table and citation links. Individual conclusions still need to be checked in the reports.
- **Record matching.** A `mentions_record` link requires a numeric `key` and an exact label from the first available column among `cisi`, `object`, `label` and `tablet`. The site must match when given. The link lists one-based data rows, excluding the header. This connects 2,877 distinct transcription records. An unmatched row stays in its table. The two transcriptions use some different site names, so a missing cross-reference can reflect spelling.
- **Sign occurrences.** The 12,925 `transcribed_sign` links retain field ID, condition, line and position within the line. Numbering starts at one in transcription order. Codes 000 and 999 retain their places in the field but do not create sign links. Keep repeated links when reconstructing a sequence. A recorded order can still be disputed.
- **Egyptian and Tamil references.** [1,204 reference characters](scripts/) connect the historical Egyptian catalogue to Unicode and distinguish Old Tamil characters, later letters and accounting symbols. [Unicode License v3](scripts/UNICODE-LICENSE.txt) covers the Unicode data.
- **Study 100 comparisons.** Each of 637 Indus signs has two Linear B or Aegean matches and two Sumerian matches. Each link carries rank, cosine similarity and a [Study 100 table row](../docs/studies/100-comparison/matches.csv). Similarity supplies no independent evidence for an Indus reading.

## Query or export the graph

Decompress `indus.sqlite.gz` with a gzip utility and open the resulting file in SQLite. To verify the whole release and export both graph tables, run these commands from the repository root with Python 3.11+ and SQLite serialization support. The second command creates a new directory containing `indus.sqlite`, `nodes.csv` and `edges.csv`.

```sh
python3 tools/knowledge_graph.py
python3 tools/knowledge_graph.py --export ../indus-graph-export
```

The graph has two main tables. `nodes(id, kind, properties)` uses unique text IDs. `edges(src, dst, kind, properties)` stores directed links between those IDs. Both `properties` columns hold JSON. The viewer includes these two tables. SQLite also contains the historical `catalog`, `occurrence`, `anchors` and `source` tables.

**Which signs occur on C-54 in the Study 144 comparison?** The seven rows give 842, 032, 031, 592, 031, 060 and 920 in order.

```sql
SELECT json_extract(e.properties, '$.field') AS field,
       json_extract(e.properties, '$.line') AS line,
       json_extract(e.properties, '$.position') AS position, e.dst
FROM edges AS t JOIN edges AS e ON t.dst = e.src
WHERE t.src = 'kg:table:144:editions' AND t.kind = 'mentions_record'
  AND t.dst = 'kg:record:64' AND e.kind = 'transcribed_sign'
ORDER BY field, line, position;
```

**Which four shapes were compared with 798?** Read the script and rank alongside the reference name.

```sql
SELECT json_extract(n.properties, '$.reference') AS script,
       json_extract(n.properties, '$.name') AS name,
       json_extract(e.properties, '$.rank') AS rank,
       json_extract(e.properties, '$.cosine') AS cosine
FROM edges AS e JOIN nodes AS n ON e.dst = n.id
WHERE e.src = 'Indus:798' AND e.kind = 'shape_comparison'
ORDER BY script, rank;
```

## Provenance and updates

The public database omits the duplicate `catalog.raw_json` copy of the upstream catalogue. The original [texts.js](https://github.com/tejesh-raut/indus-valley-script/blob/8dc5837469bc6694c05f9b310eee90b08399df9e/data/texts.js) and [face-indexed transcription](https://github.com/yajnadevam/lipi/blob/fc8813a52e183d19c441631dc26c33a4dccbea39/src/assets/data/inscriptions.csv) are pinned to specific revisions. The [baseline](../docs/baseline.md) explains the different samples. Original scans and early notebooks remain separate.

Enter new evidence in Neon first. Follow the [release procedure](postgres.md#export-from-neon) to stage a consistent read-only export. The [offline checker](../tools/knowledge_graph.py) verifies SQLite integrity, endpoint references, study coverage, table hashes, inventories, viewer contents and both archive checksums. The tests compare the historical nodes and links with digests from the original Study 96 snapshot.

To model proposed study links from the two pinned [transcriptions](../docs/methods.md), run the following command with a new output directory. The proposal can omit research recorded directly in Neon. Compare individual records with the live database before accepting any additions.

```sh
python3 tools/knowledge_graph.py --refresh data --proposal ../indus-proposal
```
