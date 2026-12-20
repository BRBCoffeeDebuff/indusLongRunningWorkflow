# Search the graph by evidence and context

[Study 146](../../docs/studies/146-context/) · [Offline viewer](../) · [Neon workflow](../postgres.md) · [SQL definitions](structure.sql)

**Start with the thing you want to compare.** In the viewer, search for `kg:topic:barley`. Four observations from Study 146 distinguish pay, a debt, an administrative account and a food offering. Plant reports from Study 150 are indexed separately by site. Follow a source link for the paper, a document link for the writing, or a spatial unit link for the physical location. Search for `bira ekmeği`, `મણકા`, `مرسو`, `آرد` or `בית אלישיב` to retrieve the original expressions. The search accepts the English glosses too.

[Study 147](../../docs/studies/147-crossing/) adds Mohenjo-daro and further Lothal observations. Search for `சிந்துவெளி வரிவடிவங்களில் எண்கள்` or `اعداد`. These are terms used in modern scholarship. The two publication observations carry no room assignment.

```sql
SELECT unit_title, witness, finding, qualification, source_ids
FROM kg.context_evidence
WHERE unit_id = 'kg:unit:HR43'
ORDER BY observation_id;

SELECT expression, english, lang, publication, url
FROM kg.context_terms
WHERE observation_id LIKE 'kg:evidence:147:%';
```

[Study 148](../../docs/studies/148-register/) links the Russian expression `в одном и том же районе` to its English gloss. Inspect `kg:evidence:148:3349` for the proposed field match and both original catalogue records. Identifier conflicts remain in the evidence even where the newer review prefers one link.

[Study 149](../../docs/studies/149-crescent/) adds the German phrase `normativen Relation zwischen Bild und Schrift` with an English search gloss and specifies the quotation through which we read it. Search for `kg:evidence:149:adhesion` to find the two tablets reported together in Room 18. The candidate identification of M-604 is a separate observation under `kg:evidence:149:604`. The three room links keep these recoveries distinct.

## Inventory evidence across both groups

[Study 152](../../docs/studies/152-inventories/) gives each Study 150 site one `case_inventory` link to an `inventory` dataset. Its `inventory_basis` points to the original observation and `supplement` leads to ordered sections of source rows. Each section has `reference_source` links. Split, site ID and source labels survive at every step to the section. ID arrays index catalogue entries without turning each one into a separate graph node. [Read a specific artifact or edition](../../docs/studies/152-inventories/access.md). Keep the same partition throughout. The inventory is a discovery tool with no gold answers.

## From a report to a test

[Study 151](../../docs/studies/151-evidence/) uses `properties->>'role'` and detailed node kinds to keep four layers separate. A `context_observation` reports evidence and cites its source. An `interpretation` cites its source and links to its observational premises via `interprets_observation`. A `hypothesis` links via `tested_by` to a site-specific `test_result`. `reviewed_record` links the result to the records considered. A `comparison_result` attached to a case by `coverage_profile` describes review effort. It is separate from the evaluation of a hypothesis. Use [the worked queries](../../docs/studies/151-evidence/access.md) to find the two mentions of Ushra-Samu and see why they need an independent source check.

## Working with the 332 sites

[Study 150](../../docs/studies/150-sites/) assigns one `archaeological_case` per sampled locality. The older, more detailed cases remain accessible through the shared place nodes. Count distinct Study 150 `site_id` values. The survey does not add 332 previously unknown localities. The holdout switch only affects the viewer. Limit analytical queries to development directly.

```sql
SELECT properties->>'region' AS region, properties->>'split' AS sample,
       count(*) AS sites, count(DISTINCT properties->>'block') AS blocks
FROM kg.nodes
WHERE kind='archaeological_case' AND properties->>'study'='kg:study:150'
GROUP BY 1,2 ORDER BY 1,2;
```

Each base observation keeps its input columns and values together. Reconstruct a row by ordinal position. For example, these samples concern the Malyan building. Compare the result to `kg:evidence:150:gold` to check the different lot.

```sql
WITH evidence AS (
  SELECT properties AS p FROM kg.nodes
  WHERE id='kg:evidence:150:N303313' AND properties->>'split'='development'
), samples AS (
  SELECT (SELECT jsonb_object_agg(col, vals->>(ord::int-1))
          FROM json_array_elements_text(p->'columns') WITH ORDINALITY AS c(col,ord)) AS r
  FROM evidence CROSS JOIN LATERAL json_array_elements(p->'records') AS src(vals)
)
SELECT r->>'LabID' AS lab, r->>'SiteContext' AS context, r->>'Source' AS source
FROM samples WHERE r->>'LabID' IN ('P-2060','P-2061') ORDER BY 1;
```

The context display joins observations at their stated scope. A site's material topics can refer to different samples and phases. Use the source row for a sample-level association.

## The public schema

The production graph in Neon supplies the data and the type registry. The five CSVs in this directory match the five live registry tables by row count and SHA-256. They describe a searchable layer over the original assertions. A detailed label stays available even where the project now uses a broader type.

| View | Unit and meaning |
|---|---|
| `kg.entities` | One original ID and source row, [entity class](entity_types.csv), detailed type and unmodified properties. |
| `kg.relations` | One directed assertion per original edge row, including repeated links. Shows both endpoint classes, [relationship](relation_types.csv), [evidence mode](modes.csv) and detailed type. |
| `kg.connections` | Both directions for navigation. Count assertions in `kg.relations`. |
| `kg.unmapped_types` | New node types and unreviewed link signatures. An unmapped row retains its original detail and a null normalized type. Publication checks require this queue to be empty. |
| `kg.context_evidence` | Attributed observation with geographic and historical scope, document, spatial unit, basis, limits, topic IDs and source IDs. The current model allows zero or one unit and document per observation. Split assertions for different units. |
| `kg.context_terms` | Original expression, source language tag, English search gloss, note and specific citation. The search gloss is an editorial aid. |

[Node map](node_map.csv) groups 374 detailed types into 28 classes. [Link map](link_map.csv) covers 748 detailed labels using 880 combinations of label and normalized endpoints. Each maps to one of 39 relationships and one of eight evidence modes. For example, two `catalogued_as` links go from a physical object to a catalogue record. The other 408 connect records or transcriptions to observations and appear as annotations. A proposal remains a proposal regardless of how many links lead to it. The historical mappings are a first editorial pass and should be reviewed alongside the detailed predicates before analysis.

```mermaid
flowchart TD
    C["Case"] -->|case site| Site["Site"]
    C -->|associated community| P["Community"]
    C -->|dated to| H["Period"]
    C -->|in region| R["Region"]
    C -->|case observation| O["Observation with basis and limits"]
    C -->|case document| D["Document or group"]
    O -->|observation document| D
    O -->|observation unit| U["Room, building or district"]
    D -->|reported find unit| U
    U -->|located in, possibly via a building| Site
    O -->|indexed topic| T["Activity or material"]
    O -->|cites| S["Regional source or edition"]
    D -->|field record where reconciled| F["Transcription"]
    F -->|transcribed sign| G["Sign at a position"]
```

A case is the scope of a question. Its site and period give the starting frame. A regional comparator or another burial can appear as a qualified observation with a different `scope` or `time_link`. A unit on a text observation indicates where the document was recovered or grouped. The activity described could have happened elsewhere. A missing unit stays null. A term can refer to a commodity, a measured trace or an interpretation. Read `basis` first.

### How to read the scope fields

| Field | Question it answers |
|---|---|
| `basis` | Is the assertion based on a text, a reverse impression, architecture, food remains, a burial offering, human collagen or an interpretation? A text can order an issue without recording completion. |
| `scope` | Does the source concern an object, one document, a series, an archive, a defined spatial unit, a district or a larger region? Pooled sites and separate burials cannot establish the contents of a package. |
| `time_link` | Is this the same find, a broad phase association, a comparison spanning periods, another phase or an unresolved relationship? Even the same phase can include more than one generation. |
| `association` | How precisely can the documentary witness be placed? For a group this applies collectively. |
| `qualification` | Which details are disputed, inferred, unobserved or unsuitable for training a reading? |

Unknown and negative observations require separate handling. Missing bones, for instance, could reflect soil, recovery methods or the scope of a catalogue. Add an absence claim only when a source actually reports a relevant search and its limits.

## Queries for the Neon SQL editor

**Compare uses of barley without treating every reference as diet.**

```sql
SELECT site, community, basis, scope, time_link, unit_title, witness,
       finding, qualification
FROM kg.context_evidence
WHERE 'kg:topic:barley' = ANY(topics)
ORDER BY site;
```

**Match merchant houses and inspect the strength of each attribution.** One house archive and one unplaced letter appear for this selection.

```sql
SELECT site, witness, unit_title, association, qualification
FROM kg.context_evidence
WHERE setting = 'merchant_house' AND witness IS NOT NULL
  AND basis IN ('archive', 'text')
  AND ('kg:topic:correspondence' = ANY(topics) OR 'kg:topic:copper' = ANY(topics));
```

**Check whether food accounts and sealings are really together.** A blank unit never counts as a match. The current pilot returns Ebla with zero exact unit matches.

```sql
WITH finds AS (
  SELECT * FROM kg.context_evidence
  WHERE basis IN ('surface','assemblage') AND 'kg:topic:sealing' = ANY(topics)
), accounts AS (
  SELECT * FROM kg.context_evidence
  WHERE basis='text' AND topics && ARRAY['kg:topic:barley','kg:topic:bread',
    'kg:topic:flour','kg:topic:olive_oil','kg:topic:wine','kg:topic:brewing_beer']
)
SELECT f.site, count(DISTINCT a.observation_id) AS site_accounts,
       count(DISTINCT a.observation_id) FILTER (WHERE f.unit_id=a.unit_id) AS same_unit
FROM finds f JOIN accounts a ON f.case_id=a.case_id GROUP BY f.site;
```

**Trace a regional term to a source and an observation.**

```sql
SELECT t.lang, t.expression, t.english, e.site, e.finding, t.publication, t.url
FROM kg.context_terms t JOIN kg.context_evidence e USING (observation_id)
WHERE t.expression ILIKE '%آرد%' OR t.english ILIKE '%flour%';
```

**Go from clay contact to the exact signs in a field.** Keep each interpretation of L-193 separate. For a sign frequency count deduplicate by `source_row` across interpretations.

```sql
SELECT e.observation_id, e.finding, r.source_row, r.dst AS sign,
       r.properties->>'field' AS field, r.properties->>'position' AS position
FROM kg.context_evidence e
JOIN kg.edges x ON x.src=e.document_id AND x.kind='field_record'
JOIN kg.relations r ON r.src=x.dst AND r.kind='transcribed_sign'
WHERE e.document_id='kg:witness:L193'
ORDER BY e.observation_id,r.source_row;
```

## Adding evidence

Use the [transaction and export protocol](../postgres.md). Reuse an existing normalized type if its definition fits. For a new detailed type or endpoint combination, review the definition, direction, evidence mode and at least one real example. Add the registry mapping to Neon in the same reviewed transaction as the assertion. Inspect unmapped rows and check cardinality before committing. A new body of historical work deserves a source, observation or study ID. Avoid naming a new predicate after the experiment.

Preserve source-language titles, access level, locators, uncertain readings, normalization choices and differences of opinion. Attach English glosses only to their cited senses. Give competing readings distinct observations. Record distance, phase and deposit integrity when published. A museum collection city, a modern country and a historical community answer separate questions.

The six-table archive keeps its original public format. The normalized layer is supplied alongside it and embedded in the viewer. The default `python3 tools/graph_schema.py` emits read-only SQL to verify the registry. Use `--install-recovery` only after restoring the six tables in a separate recovery database with no existing registry. It creates the tables, views and mappings there. Never load a release over the live registry.
