# Study 152 · Artifacts, rooms and writing across both site groups

[Coverage at every site](coverage.csv) · [Search and reproduce](access.md) · [Source register](sources.csv) · [Find reports](reports.csv) · [Field dictionary](columns.csv) · [Frozen partition](../150-sites/plan.md)

**Collect evidence on both sides. Restrict discovery to development.** Study 150 assigned 332 sites in seven regions to geographic blocks. Study 151 reviewed nine development sites closely. Those outcomes stay in that study. The new inventory applies one collection procedure to the original 232 development and 100 reserved sites. Neither the sites nor their blocks moved. No predictions have been scored on the reserve.

## What is covered?

| Unit counted | Development | Reserved |
| --- | ---: | ---: |
| Sites with an inventory | 232 | 100 |
| Dated samples | 2,146 | 996 |
| Samples with a context string | 1,599 | 720 |
| Plant records | 73 | 20 |
| Egyptian site entries | 28 | 12 |
| Anatolian atlas crosswalks | 8 | 2 |
| Additional cited report passages | 9 | 23 |
| CDLI catalogue IDs | 134,239 | 33,807 |
| IDs with an ATF edition entry | 51,313 | 3,595 |
| IDs with a numbered line detected | 50,259 | 3,491 |
| IDs with a square or findspot remark | 13,673 | 1,557 |
| IDs with excavation numbers | 31,708 | 3,114 |
| Met object records | 2,009 | 587 |
| Met entries with a locus | 468 | 78 |
| Met titles or object names flagged for writing review | 101 | 23 |
| Indus catalogue records | 4,340 | 0 |
| Indus fields, including incomplete and damaged ones | 5,314 | 0 |
| Fields with room or grid data | 2,185 | 0 |

**Do not add these columns to estimate unique artifacts.** A museum accession can also appear in a writing catalogue. An object can carry multiple fields, and a publication can join fragments or describe copies. The figures include possible proveniences, material outside the Bronze Age, multiple historical phases and uncertain readings. Catalogue coverage is strongly uneven. A zero means no match in this pass.

| Evidence available for follow-up | Development sites | Reserved sites |
| --- | ---: | ---: |
| Artifact catalogue records or a textual lead | 87 | 43 |
| Literal room or chamber mention | 18 | 11 |
| Additional sites with ambiguous room/grid codes | 7 | 0 |
| Writing index or lead | 71 | 19 |
| Writing index and a room mention somewhere at the site | 9 | 4 |

That last row is a search queue. It does not establish that writing was found in a room, much less that writing and another object came from the same deposit. Of the 100 reserved sites, **81 still lack a writing lead and 89 lack a literal room mention** in this pass. The sites all have records and the same fields. They do not all have equivalent archaeological documentation. There are no inferred negative findings.

## What does an observation mean?

* **Object** records preserve the source's own identifiers, form, material, chronology and qualifications where supplied. A field number, museum ID, edition ID and sample lab number are different kinds of identifiers.
* **Room and depositional context** retain reported wording, including German remarks in CDLI, Indus room/grid and block/house columns, and museum locale, locus and expedition. A room keyword is a screening signal. A grid, tomb, deposit, building and city are distinct. A repeated room number requires a site, operation, building and phase check. A discard deposit can be far from where an object was used.
* **Writing** includes all accepted catalogue matches regardless of genre, object class, line length, script, legibility or decipherment. The index covers numerical and administrative documents, school texts, monuments, sherds, jar marks, papyri and other records where the sources provide them. Marks, motifs, seal impressions, title matches and published readings retain different evidential status. The [edition lookup](access.md) retrieves original public ATF entries, including repeated headers. A header alone can lack lines. No donor translation is transferred to Indus signs.
* **Association** starts with a single source row. The evidence from Nippur House F names Room 205, a floor and tablets. The Harappa report describes an exterior secondary deposit. At Tell Brak, debris around graves contains sealings. A school, store or funerary function needs a separate argument in each case. The [reports](reports.csv) include the locator, what was reported and the limitation. They include both partitions. The [source list](sources.csv) preserves original titles and English glosses for Japanese and Turkish work alongside the prior multilingual collection.
* **Coverage** records candidate leads across the ten domains of Study 151, with separate artifact and room columns. The profile is a mechanical index, not a replacement for the prior attributed judgments. Disagreements remain unassessed in this common pass. Curated sources and historical interpretations are preserved. A term hit never promotes a proposal to fact.

## What can be tested?

The previous discovery-only restriction on *collection* no longer applies to this inventory. All three bulk files were scanned against a common place register. The 32 supplemental passages were selected by hand to fill gaps, including a source check for every reserved Indus locality. Manual review effort is uneven. The reserve is public and was seen during curation. Keep outcomes independently adjudicated and sealed from fitting. Use one partition per process. The two downloads contain the same schema.

- [Development records · gzip JSON Lines](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/152-inventories/development.jsonl.gz)
- [Reserved records · gzip JSON Lines](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/152-inventories/holdout.jsonl.gz)

### Original edition extracts

[Development ATF · gzip](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/152-inventories/development.atf.gz) · [Reserved ATF · gzip](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/152-inventories/holdout.atf.gz)

Transliterations and related text come from the [Cuneiform Digital Library Initiative](https://cdli.earth), August 2022 bulk release, with the original P-numbers retained. Credit CDLI and the original editions when reusing this material under the [academic reuse terms](https://cdli.earth/terms-of-use). There are 51,332 development entries and 3,599 reserved entries after preserving repeated headers. No P-number occurs on both sides. These are derived extracts of public text, without scans. The [query tools](access.md) can return a single text with its site metadata.

**An important design limit remains.** Study 150 assigned known catalogue sites to development. The 16 reserved Indus sites have no exact matched field in the pinned Indus export. The reserve cannot validate a reading of those sign strings or estimate writing prevalence. It can support prospective context questions where source quality permits. Obtain independently transcribed, previously unused inscriptions for sign testing. Keep them in their original site blocks.

Before testing, freeze the question, phase window, definition of a valid object-to-context link, uncertainty policy, baselines and scoring rule. Exclude mixed contexts where primary deposition is required. Check shared editions and artifacts across groups. Score by site and block. A test without enough independent cases remains unevaluable.

## Source limits

The [matched labels](matches.csv) cover a reviewed subset of name variants. The catalogue pass uses the August 2022 [CDLI bulk release](https://github.com/cdli-gh/data) and [Met Open Access](https://github.com/metmuseum/openaccess). Retain the [CDLI attribution and terms](https://cdli.earth/terms-of-use). Study 150's live CDLI totals can differ from this older release. All matched ID sets are recoverable. Of 5,680 original Indus fields, 366 have no accepted site crosswalk here and remain accessible in the [original file](../../../data/inscriptions.csv). Additional museums, excavation archives, publications and unindexed scripts need further work. This is an inventory of the named sources, with no claim to exhaust all writing ever recovered.
