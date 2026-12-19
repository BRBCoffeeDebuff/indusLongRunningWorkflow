# How to check a reading

[Project overview](../README.md) · [Progress review](progress.md) · [Disc study](studies/093-discs/) · [Sign-pair study](studies/094-sign-pair/)

## What the labels mean

| Example | Interpretation |
|---|---|
| H-248, M-935, L-146 | Object labels for Harappa, Mohenjo-daro and Lothal in the *Corpus of Indus Seals and Inscriptions* (CISI) |
| 1273, 3330, 2088 | Keys for those objects in the pinned transcription. A suffix such as .1 identifies a source row. |
| 740 920 320 | Three sign identifiers in the digital catalogue. Preserve leading zeros. Mahadevan’s sign numbers use a different system. |
| M77 | A text entry in [Iravatham Mahadevan’s 1977 concordance](https://archive.org/details/TheIndusScript.TextConcordanceAndTablesIravathanMahadevan). It is a cross-reference to check against the object. |
| Left, right, first, last | Positions in the recorded display order. The original seal face and a positive impression are mirror images. The spoken order remains open. |

A **field** is a separately recorded line. A **design** is an exact sequence of signs. A line can be recorded as complete on a broken object. The preserved surface, editorial reading and reconstructed portion require separate judgments.

## Trace the evidence back to an object

Start with the plate and check any alternate view. Match its catalogue label to the excavation identifier before using an area, building or phase. For example, compare [H-248](https://ignca.gov.in/Asi_data/76884.pdf#page=253), the [museum index](https://ignca.gov.in/Asi_data/76884.pdf#page=407) and [Vats’s entry 3](https://archive.org/details/in.gov.ignca.18220/page/n126/mode/1up). Field 12538 is better supported than the conflicting digital 12588. The two chert weights in the same square have a different recorded depth.

The evidence graph keeps an object, a source observation and a proposed reading separate. A shared sequence links objects. A findspot records deposition. Neither link proves identical ownership or meaning. The [claims table](studies/093-discs/readings.csv) illustrates the separation. The cumulative SQLite graph lives in the research archive.

## Reproduce the four tables for studies 93 and 94

Use Python 3.10 or later with the standard library. From the repository root, download the [pinned source](https://github.com/yajnadevam/lipi/blob/fc8813a52e183d19c441631dc26c33a4dccbea39/src/assets/data/inscriptions.csv) once. The download stays in the ignored data directory. The script accepts an existing copy at any path.

```sh
mkdir -p data
curl --fail --location https://raw.githubusercontent.com/yajnadevam/lipi/fc8813a52e183d19c441631dc26c33a4dccbea39/src/assets/data/inscriptions.csv --output data/inscriptions.csv
python3 tools/recount.py data/inscriptions.csv
```

[The script](../tools/recount.py) checks the input SHA-256 and compares four generated tables with the stored versions. Add `--write` to regenerate the files when editing the analysis.

- [Disc orders](studies/093-discs/orders.csv) excludes both discs and fragments. For each order, count the six successive pairs in other distinct lines. A repeated transition within a line counts each time. Check both fragments without wrapping.
- [Sign frequencies](studies/094-sign-pair/frequency.csv) counts each distinct line once per subset. A line containing a group several times contributes one hit.
- [Position comparisons](studies/094-sign-pair/comparisons.csv) contains every target position and its comparison counts. Positions start at one on the left.
- [Matched results](studies/094-sign-pair/results.csv) sums the control fractions for comparable targets. A comparison set of size zero contributes to neither observed nor expected hits.

### Selection rules

Use rows marked complete with a plus at each boundary and hyphen-separated three-digit codes. Exclude 000 and 999. Retain the earlier studies’ exclusion of key 6000, BM-123208 from Dilmun. This gives 3,591 recorded lines and 2,157 distinct designs. No proposed translations from the source enter the analysis.

For the restricted sample in study 94, remove H-248, H-1922, M-935 and M-1601 before counting designs. For comparisons within a site and object class, collapse identical lines **within each site and class**. A sequence on both a seal and pottery then contributes once to each class. This is why 11 designs with 320 yield 12 positions in the full site-and-class analysis. Classes use the part of the catalogue type before the first separator. Object metadata use the first source row for that key.

The recount covers the four tables above. The [disc evidence guide](studies/093-discs/evidence.md) describes additional archival results, including the separate Sumerian comparison. A numerical replay cannot verify a photograph, a restoration or an excavator’s interpretation of a building.

## Reproduce the eleven tables for studies 95 and 96

Keep the first download above. Add the [second transcription export](https://github.com/tejesh-raut/indus-valley-script/blob/8dc5837469bc6694c05f9b310eee90b08399df9e/data/texts.js) for object identifiers and editorial differences. The two exports share material. Agreement between them cannot count as two independent witnesses.

```sh
curl --fail --location https://raw.githubusercontent.com/tejesh-raut/indus-valley-script/8dc5837469bc6694c05f9b310eee90b08399df9e/data/texts.js --output data/texts.js
python3 tools/boundaries.py data
```

[The script](../tools/boundaries.py) verifies both file hashes. It parses the data in the second file as JSON without executing JavaScript. Use `--write` to regenerate tables. The two sources.csv files are manual records of readings and page references. They are outside the eleven generated tables.

### Study 95

- [Field boundaries](studies/095-boundaries/boundaries.csv) and [companion inscriptions](studies/095-boundaries/companions.csv) use all 5,679 source rows for 4,694 keys. There are 902 keys with multiple rows. Split at each of 124 internal slashes. Preserve unknown codes as tokens and extract three-digit codes even on broken lines. The column raw_forward_keys counts keys with the pair together in catalogue order. The split check asks if the two codes ever occur in different segments on one key, even away from their ends. The isolation check accepts either order. These are transcription boundaries.
- [Alternative groupings](studies/095-boundaries/mergers.csv) uses only the 2,157 complete designs. Replace every selected variant with one shared token before counting distinct designs. The subset no_sherd removes key 3815. The condition filter keeps Fair, Good and Fine.
- [Objects](studies/095-boundaries/objects.csv) includes the six variants and the disputed key 4143. The field_export column may combine the excavation number and the publication entry. The field_catalog and id_no columns separate those numbers in the other export. A single_catalog_text can describe just one of several surfaces. Reconstruct the surface comparison from all_fields.

### Study 96

- [Cuts](studies/096-two-parts/cuts.csv), [pairs](studies/096-two-parts/pairs.csv) and [substitution](studies/096-two-parts/alternatives.csv) omit keys 2322, 2382, 2978, 3725, 3726 and both records of Harappa 11794, keys 236 and 1166. Deduplicate after filtering each subset. The outer_four check truncates matching lines to the first or last four signs, keeping shorter lines whole. The shared column counts identical preceding strings for both alternative endings.
- [Ranking](studies/096-two-parts/ranking.csv) and [exchanges](studies/096-two-parts/exchanges.csv) retain the five series objects as one design and exclude the cylinder. Rank by the lesser of the two counts of longer parallels, excluding the target itself. For the graph, keep the 378 four-sign designs. Each edge joins the left pair to the right pair. A square uses two distinct pairs on each side and all four possible edges. Sum the squares column and divide by four to count unique squares.
- [Images](studies/096-two-parts/images.csv) groups the first catalogue motif label before any colon. Skip missing, dash and None labels, the series and both cylinder records. Compare distinct combinations of object key, complete design and motif within each site for seals. A seal with two different lines can contribute twice. A pair anywhere in the design counts. Only motif classes seen among the positive records are shown.
- [Objects](studies/096-two-parts/objects.csv) includes the three adjacent pairs and the alternative 002 550, each in both orders, selected comparisons and the extra examples in the four-cell table. All graph rows include object keys for looking up further parallels in the original data.

### View and verify the graph

Download the [viewer ZIP](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/indus-comparison.zip), extract [compare.html](compare.html) and open it locally with JavaScript enabled. It contains all the data for the comparison. Only links to external sources require a network connection. In a cell, +4 means four further catalogue records carry the displayed design. Select the cell to see the full list.

```sh
python3 tools/check_graph.py data/inscriptions.csv
python3 tools/explore.py data
```

[The independent check](../tools/check_graph.py) recomputes the exchanges by joining the four-sign data four times in SQLite. [The viewer generator](../tools/explore.py) validates the HTML against the graph and the two pinned inputs. Add `--write` to rebuild both the viewer and its standalone ZIP.

The optional [archive script](../tools/append_graph.py) requires the separate study 93 database. Run `python3 tools/append_graph.py data phase93.sqlite.gz phase96.sqlite.gz` with Python 3.11 or later and SQLite serialization support. It adds study results, observation links, and the 378 designs to a new copy. Transcription records have their own nodes. Links to older catalogue records require matching keys, site and label. Both readings of Harappa 11794 point to a shared excavation identifier. The archive is separate from the public-facing documentation.

## Reproduce the four tables for study 97

Run `python3 tools/robustness.py data` with the same inputs as study 96. Add `--write` to regenerate the tables. The [script](../tools/robustness.py) enumerates combinations under all three possible cuts.

- [Sets](studies/097-exchanges/sets.csv) lists the same four designs in a fixed order. The first beginning combines with ending X and then Y, followed by the second beginning with X and then Y. Each cell lists all catalogue keys. The compatible cuts are those that generate exactly the same set of four distinct lines from two beginnings and two endings. For the middle cut to be unique, signs at positions two and three must both vary.
- [Filters](studies/097-exchanges/filters.csv) counts designs after restricting the witnesses in each sample. A design qualifies if at least one record meets every restriction. The only2 column counts squares compatible with the middle cut alone. Two keys need not imply two physical objects.
- [Exclusions](studies/097-exchanges/exclusions.csv) retains the five tablets as one design for the square counts and excludes them for the parallel counts, as in study 96. Cylinder records stay excluded.
- [Outlines](studies/097-exchanges/outlines.csv) merges 861 into 817 in the last position, deduplicates the lines and tests the three cuts again. This approximates one editorial decision.

## Reproduce the ten tables for study 98

Run `python3 tools/harappa.py data` with the two pinned inputs from study 96. Add `--write` to regenerate the tables. The [script](../tools/harappa.py) checks the inputs with the same reader as study 95. The [source register](studies/098-harappa/sources.csv) records separate observations from the plates and catalogue.

- [Pairs](studies/098-harappa/pairs.csv) requires a Harappa tablet with exactly two fields, both complete. Exactly one must be 700 and a single code in 031–039 in either order. The other field is the companion. Mound codes use the start of the area string. ETTrench and ET- belong to ET, ETrench to E. A dash means outside the E, ET and F comparison or unspecified.
- [Groups](studies/098-harappa/groups.csv) counts the listed signs anywhere in the companion. Count each distinct companion design and tall stroke count once. The either test allows the group in either order and groups a line and its reverse together. Incised uses TAB:I. The condition filter keeps Fair, Good and Fine.
- [Transfer](studies/098-harappa/transfer.csv) and [trials](studies/098-harappa/trials.csv) compare mounds. Use a prediction only with one observed training count for the same companion. The baseline predicts the most frequent training count on the same scored cases. The mode_all column extends that guess to all test cases. Ties use the smaller code.
- [Fragment](studies/098-harappa/fragment.csv) excludes key 762. The leave-out rows also omit the six complete parallels. The four subset uses only the companion fields paired with four tall strokes. The opposite_order test reverses all lines before checking the ending. [Objects](studies/098-harappa/objects.csv) preserves multiple source fields and, when identifiers agree, the other catalogue's single selected field.
- [Validation](studies/098-harappa/validation.csv) and [recovery](studies/098-harappa/recovery.csv) use two groups of Harappa tablets matched by key, site and label across exports. The modern sample uses field numbers starting with H and a year in 80–99 or 2000–2099 followed by a hyphen. Of the rest, those with positive numerical M77 references form the earlier sample. These labels refer to documentation history. Exclude 621, 665 and 762 from both. For each distinct modern line of length at least three, hide its first sign, find older lines ending in the remainder with at least one more sign and predict the immediately preceding sign if unanimous. Blank predictions are abstentions. The equal-length and exact-copy removal tests are separate restrictions on the comparison set.
- [Count test](studies/098-harappa/count_test.csv) and [predictions](studies/098-harappa/count_trials.csv) restrict that test to paired tablets with companions of at least three signs. Score each distinct companion and count combination once. The trials list only cases with a usable parallel. The baseline uses the most common initial sign in the earlier combinations. The comparison that requires the same count can remove examples and errors together.

## Adding a study

Give each study its own numbered directory. Record what was already known at the time of the prediction. Include the objects and source pages, the count of independent designs, alternative readings, the control, failed predictions and what would change the conclusion. Link corrections to the earlier study so readers can follow the change.
