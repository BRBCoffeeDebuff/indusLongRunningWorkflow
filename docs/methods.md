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

## Reproduce Study 93

Use the [baseline and commands](baseline.md) for all six Indus tables and the two Sumerian accounting tables. The disc orders table also appears in the shorter check below.

## Quick check of four tables across studies 93 and 94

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

The recount covers the four tables above. The [disc evidence guide](studies/093-discs/evidence.md) describes the remaining reproducible tables, including the separate Sumerian comparison. A numerical replay cannot verify a photograph, a restoration or an excavator’s interpretation of a building.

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

## Reproduce the ten tables for study 99

Run `python3 tools/tablet_size.py data` with the two inputs from study 96. The [script](../tools/tablet_size.py) verifies nine tables with the standard library. The tenth, [alignment](studies/099-size/alignment.csv), requires photographs and the separate procedure below. Both scripts accept `--write` to regenerate results.

- [Signs](studies/099-size/signs.csv) counts raw fields after excluding key 6000 and exact three-digit codes in the usual complete designs. [Editions](studies/099-size/editions.csv) checks how dropping the possible duplicate and merging the figure codes affect study 98. The tests of sign identity leave the underlying transcriptions intact. [Links](studies/099-size/links.csv) is a manual list of relationships between source records. A probable identification remains separate from an observation.
- [Dimensions](studies/099-size/dimensions.csv) joins study 98's paired selection to measurements. The field and other_shape columns require matching key, site and catalogue label in the second export. Zero means no usable positive point measurement. Inspect recorded_thickness for ranges. [Register](studies/099-size/register.csv) converts [seven manually transcribed measurements](studies/099-size/vats.csv) at 25.4 mm per inch. The first two columns of measurements in the narrative are axes, regardless of orientation. Vary both by half a sixteenth of an inch as an illustration of rounding. These ranges have no probability interpretation.
- [Size test](studies/099-size/size_test.csv) and [ratios](studies/099-size/ratios.csv) compare median sizes at each count. Require complete preservation, positive horizontal and vertical measurements and recorded material and outline. Thickness comparisons also require a positive thickness. Group on technique, material, outline, period label and companion. For each pair of counts, score +1 if the higher count has the larger median, 0 for a tie and −1 otherwise. Average first over pairs, then over groups of the same design and finally over designs. Enumerate permutations of medians within each group and combine the score distributions by convolution. The two-sided probability counts absolute scores at least as large as the observed one. It assumes exchangeable medians, a weak assumption with different group sizes and shared production histories.
- The period test uses the catalogue as supplied. The audit drops keys 260, 1338, 5470 and 1816. The no2355, merge and stratum tests add one more change to the audit, respectively dropping 1836, treating 400 740 178 as 400 740 176 or requiring the same reported stratum and area. The fair, reverse and undated tests independently change the period test by restricting condition, pooling reverse order or relaxing the time restriction. Length and length_all group by companion length in place of sign identity, with the latter dropping period. Weight each such group equally. The relative error in ratios is the absolute difference between the size ratio divided by the count ratio and one.
- [Outline test](studies/099-size/format_test.csv) and [predictions](studies/099-size/predictions.csv) retain complete objects with recorded shapes. Count a combination of design, outline and count once per technique. Hold out a full design and predict the most common count for the outline in the remaining sample, falling back to the technique's mode if needed. Ties take the smaller count. [Repeated tests](studies/099-size/repeated.csv) use 500 shuffles of whole designs into five groups, seed 99. Scores are mean correct counts over 500 partitions. Mound transfer removes every target design from training and excludes ET. The no_series tests omit both versions of the trio.

### Compare the photographs

Extract [the viewer ZIP](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/plate-viewer.zip) and open compare-plates.html. Press **Load archive photographs** to request the scans directly. The ZIP contains a schematic diagram, links, coordinates and scores. The browser displays the selected crops in matching frames and lets you reflect the second one. The overlay omits the extra small alignment adjustments used in the score.

For a local copy with photographs, run the following from the repository root. The first command downloads the four public scans, verifies the [hashes](studies/099-size/scans.csv), and saves a private copy at `data/plates/compare-offline.html`. It also accepts previously downloaded scans in that directory with the names b197.jpg, b201.jpg, c260.jpg and c376.jpg. The second verifies the public viewer. The last needs NumPy, SciPy and Pillow, tested with 2.3.5, 1.17.0 and 13.0.0 respectively.

```sh
python3 tools/compare_plates.py --offline data/plates
python3 tools/compare_plates.py
python3 tools/plates.py data/plates
```

[Plate analysis](../tools/plates.py) uses [manual windows](studies/099-size/windows.csv) with top-left origin and exclusive far edges. Resize luminance to 80 × 48 and subtract Gaussian smooths at 1.25 and 5 pixels. Compare a central ellipse of radius 0.80 of each half-axis, then repeat at 0.65. Sample every other pixel. For each face, test both orientations with shifts of 0 or ±4 pixels horizontally and 0 or ±2 vertically, angles 0 or ±5 degrees and scales 0.95, 1 or 1.05. Average the best Pearson correlations from aligning each view onto the other. The pair score averages the two best face scores. A and B identify the design and stroke faces here. The 13 selected views include repeat photographs and objects chosen for similarity. Use the ranks as descriptive evidence only.

## Reproduce Study 100

Start with [the transcription from the baseline](baseline.md). From the repository root, run these commands with Python 3.12. The first installs the versions used for the comparison in a virtual environment. The second downloads the [four pinned inputs](studies/100-comparison/sources.csv) into the specified folder and verifies three result files against the published Sumerian readings.

```sh
python3 -m venv data/env
data/env/bin/python -m pip install numpy==2.3.5 scipy==1.17.0 Pillow==13.0.0
OPENBLAS_NUM_THREADS=1 data/env/bin/python tools/visual_transfer.py data/inscriptions.csv data/comparison --fetch
```

The optional fourth check reconstructs the readings. Use the same [CDLI archive as Study 93](baseline.md#optional-independent-comparison-with-accounting-texts) and the Oracc file downloaded above.

```sh
python3 tools/sumerian.py data/comparison data/cdli.zip
```

[The source lookup](../tools/sumerian.py) uses main sign entries with one Unicode glyph and uniquely mapped simple lower-case readings, excluding ŋ to avoid an ambiguous conversion. Match an annotated noun, verb or adjective with identical spelling before the gloss. Require at least five instances per retained entry. The table records the first matching text ID in sorted file order. Restricted spellings and glosses favour common simple forms. The lookup retains ambiguous meanings and entries glossed as unknown.

[The comparison](../tools/visual_transfer.py) reads ICIT S-code images and renders the reference characters at 192 pixels. Trim each ink box at intensity 128, fit its longer dimension to 56 pixels, preserve aspect ratio, centre it on 64 × 64 pixels, then smooth with a Gaussian of width σ = 1.6 pixels. Rank cosine similarity in the original orientation with Unicode order breaking ties. Keep the top two per reference and the gap. The frequency column counts sign tokens across complete fields, including repeated designs. FreeType or image library differences can affect the last decimals. Preserve leading zeroes when opening CSV codes in spreadsheets. Both scripts default to verification and accept `--write` to replace their own output tables.

## Reproduce Study 101

Run `python3 tools/cross.py data` with the [baseline transcription](baseline.md) and the [second export from Study 96](#reproduce-the-eleven-tables-for-studies-95-and-96). The [script](../tools/cross.py) uses the standard library. It reads both files through the Study 95 parser and verifies nine tables. Add `--write` to regenerate them. Simulation results were generated with Python 3.12. The [study](studies/101-cross/) distinguishes the catalogue results from readings of the [plates and registers](studies/101-cross/sources.csv).

- [Witnesses](studies/101-cross/witnesses.csv) retains Harappa TAB:I entries with 681 or 687, 740 followed by 032, or 032 followed by a short group. Split damaged fields at slashes and keep the original marks visible. A positive cross_pair here only requires the visible portion of a field to consist of the designated pair. Attach the alternate reference only where site, key and label agree. For all two-field calculations require exactly two recorded rows with both qualifying as clean. Sort the two strings as an unordered pair and retain the order within each. An inscribed field can be one line on a multi-line face. Only inspection of the object can establish the physical layout.
- [Summary](studies/101-cross/summary.csv), [exchanges](studies/101-cross/exchanges.csv) and [separate witnesses](studies/101-cross/separate.csv) count distinct pairs of fields for each sample. At each internal cut write the lines as AB and CD. Require A and C to differ and B and D to differ. Form AD and CB and discard unchanged pairs. The cut columns give the number of codes in A and C. Count each distinct two-way exchange once. Separately count original designs for which both new fields are known as whole clean fields elsewhere, including on objects with different numbers of fields. The Harappa sample requires TAB:I, the fair sample also requires both rows Fair, Good or Fine with complete preservation. Apply each filter to witnesses too.
- The exact search preserves all codes. The small_mark search maps 014 and 025 to S. The broad search maps 003–007, 012–020, 025–029 and 059 to S. These are alternative assumptions for the exchange search only. The [H-304 table](studies/101-cross/editions.csv) varies the initial comb and 059 versus 028, counting whole fields elsewhere for each version. It leaves every source record unchanged.
- [Randomization](studies/101-cross/randomization.csv) counts original catalogue keys with at least one successful separate-witness exchange. Each field instance is used once per draw, including repetitions. Fix the complete inventory in the relevant scope. Each exchanged field differs from both originals by construction. Shuffle the fields freely, then within each unordered pair of lengths, then also require the same site, type and shape. With unequal lengths permute long partners among short partners. With equal or unconstrained lengths shuffle all fields and pair consecutive entries. For each group the expected number equals the number of eligible unordered pairs of instances divided by the number of possible partners for one instance. Sum these expectations. Only groups with possible matches enter the simulation. Reset the seed to 101 for each of the six runs of 20,000 trials. Catalogue keys can overcount actual objects. This exploratory model describes accidental matches conditional on the chosen inventory.
- [Association](studies/101-cross/association.csv) and [controls](studies/101-cross/controls.csv) start with Harappa TAB:I. Take a two-sign field beginning with 690 or 692 and ending in 681 or 687. Look for 032 followed by a broad short group anywhere in its companion. Compare non-target two-sign fields with the same object shape and companion length. Count distinct ordered combinations once per stratum. If both fields have two signs, consider each orientation. Expected hits sum the control proportions on matched cases. The outside tests omit H-2108, H-2109 and H-917. The fair tests also require intact objects and at least fair readings.
- [Prediction](studies/101-cross/prediction.csv) records all training designs for the third position after the prefix 400 740. Require two clean fields, exclude H-2110, and vary shape and the other face as shown. The two removal rows check the effect of losing each of the closest rectangular designs.

## Reproduce Study 102

Run `python3 tools/bangles.py data` with the [baseline transcription](baseline.md) and the [second export from Study 96](#reproduce-the-eleven-tables-for-studies-95-and-96). The [standard-library script](../tools/bangles.py) verifies eleven CSV files. Add `--write` to regenerate them. The [source register](studies/102-bangles/sources.csv) and [survey transcription](studies/102-bangles/survey.csv) are manual inputs. The [report](studies/102-bangles/) explains the readings of photographs and the [plan](studies/102-bangles/plan.md) records what was already known at each step.

* **Physical evidence.** Survey field numbers omit the year prefix 83-. Convert centimetres to millimetres. Use the larger of the diameter values as the outside measurement, following Franke’s ranges on p. 126 and the geometry of the ring. Her note 26 gives the labels in reverse order. Retain the individual 60 mm value for 620 despite the 59 mm maximum in note 18. A blank indicates unknown. The groups are manual readings of the local variant classes in Appendices II–III, in printed order. A slash separates the two faces of 628. Interpret its front as three drawn elements despite the prose count of two. No digital sign numbers are imputed. Grid coordinates must match literally. Compare every unordered pair once. [Differences](studies/102-bangles/differences.csv) are absolute. [Ranks](studies/102-bangles/ranks.csv) include the target pair among ties. Shared pieces make pairs dependent. [Identities](studies/102-bangles/identities.csv) records the export matches and disputed field numbers.
* **Cross-media search.** The [transfer table](studies/102-bangles/transfer.csv) counts keys containing each sequence in supplied order, once with all transcribed fields split at slashes and again with the Study 95 screen. A design is an exact complete field. Whole keys have an entire field equal to the query. [Witnesses](studies/102-bangles/witnesses.csv) preserves the original lines and their eligibility in row order. Three-digit codes should be imported as text.
* **Counting rule.** In [neighbors](studies/102-bangles/neighbors.csv) each distinct combination of field design, outline code and adjacent stroke code counts once per scope. Ignore order for adjacency. A field can have different neighbours, and C-20 has the same adjacency twice. Pool identical designs across media for the overall row. [Scores](studies/102-bangles/scores.csv) first use 031–035, then add 001–005 and finally add 013 as three. Test the displayed stroke counts only. A numerical translation would require additional evidence.
* **Order.** [Orders](studies/102-bangles/orders.csv) keeps every run starting with 740 and containing 032 or 013 in one of the next two positions. [Frames](studies/102-bangles/frames.csv) changes 740 032 X to 740 X 013 and requires identity everywhere else. Run separately on tablets, seals and pooled designs. These scopes overlap.
* **Prediction.** [Following](studies/102-bangles/following.csv) lists the votes for a following sign when the context is present and a next position exists. No target with a missing sign contributes. [Holdouts](studies/102-bangles/holdouts.csv) tests all complete positions after 740 840. Remove all designs recorded at the held site from training across every medium. Each distinct training field position votes once. Predict the unique most frequent sign and abstain on ties or an empty pool. Test one position per design and site, restricting the longest rule to the matching prefix. The site labels reflect catalogue geography. A shared design can occur in more than one test set.

## Reproduce Study 103

Run `python3 tools/rods.py data` with the [baseline transcription](baseline.md) and [second export](#reproduce-the-eleven-tables-for-studies-95-and-96). The [standard-library script](../tools/rods.py) checks seven CSV files. Add `--write` to regenerate them. The [plan](studies/103-rods/plan.md) distinguishes the initial questions from the search for the group beside the animal. The [report](studies/103-rods/) explains the visual readings.

* **Records.** Use the manual [plate register](studies/103-rods/editions.csv) and [sources](studies/103-rods/sources.csv) to [compare editions](studies/103-rods/crosswalk.csv). Check the object, excavation and text identifiers and the existence of the source tags. [Witnesses](studies/103-rods/witnesses.csv) gives all digital fields for the main comparisons and the single field in the second export. It includes VS 3063 as an edition check. No overrides feed back into the counts.
* **Image labels.** [Motifs](studies/103-rods/motifs.csv) counts each object key once per scope in the first export, including incomplete fields. Use the exact label `Rhin`. Treat a dash, blank or `None` as unclassified. A longer field takes precedence if present. Forms count distinct strings with the chosen codes, retaining gaps. The [control](studies/103-rods/controls.csv) requires all fields on a relief tablet to pass the baseline screen and to repeat one single sign, with some label assigned. Generic labels such as `Mult` need individual review.
* **Five positions.** [Frames](studies/103-rods/frames.csv) counts fields and distinct strings, first screened, then with both boundaries present, then including open fragments. Exclude split fields. Check positions 1, 2 and 5 against 400, 740 and 240. The possible count includes exact hits and allows an unresolved code in those positions. The tablet and seal groups are subsets of the nonrod comparison.
* **Match options.** [Candidates](studies/103-rods/matches.csv) uses every screened field, even if another field on that key is damaged. Fixed matches require equal lengths. In the second search allow deletion of one edge zero at either or both ends. Keep internal zeroes as single gaps. Repeat after grouping 803, 832 and 838. A two-field match must occur on one key in different fields. Options count distinct original strings, even under the more tolerant matching rule.
* **Artificial damage.** For [every ordered pair](studies/103-rods/damage.csv) of two complete fields on a relief tablet with target length four or greater, remove that pair and its reversal and all copies. Search the remaining complete two-field relief tablets. Compare all visible positions at fixed length and then require an exact companion field. Score the first sign and the other hidden sign separately when all candidates agree at that position. Absent and ambiguous are abstentions. This tests partial transfer to new pairings. Exact recovery of both signs with the same companion is impossible under this exclusion. The 31 five-sign cases are ordered pairs, so a field with two different companions contributes twice.

## Reproduce Study 104

Use the pinned CSV and JS files from [the instructions for studies 95 and 96](#reproduce-the-eleven-tables-for-studies-95-and-96). Python 3.10 or later with the standard library is sufficient.

```sh
python3 tools/test_horn.py
python3 tools/horn.py data
```

[The study script](../tools/horn.py) compares eleven generated CSV files byte for byte. Add `--write` to regenerate them. See the [source audit](studies/104-horn/sources.csv) for the manual observations. The [plan](studies/104-horn/plan.md) records which tests followed inspection of the data.

* **Object links.** The Wells reference lists are transcribed in the script. Six plate references use explicit key assignments. [Inventory](studies/104-horn/inventory.csv) retains repeated citations and records gaps. [Records](studies/104-horn/records.csv) contains selected objects with fields, using identifiers as supplied. The second export can contain just one field for a multi-field key. Check the plates before drawing conclusions about discrepancies.
* **Animal labels.** [Animal counts](studies/104-horn/animals.csv) use the prefix before the colon, accepting only the 16 animal categories in the script. The inclusive sample allows a code anywhere in a damaged or split field. The screened sample requires that code in a complete field. One vote per key, regardless of repeated lines. For [specificity](studies/104-horn/specificity.csv), require all fields for a key to pass the baseline screen and give one identical design. For each sign present on two or more qualifying keys of a given type, count the distinct designs, sites and labels.
* **Neighbors.** The targets are 503, the curved set 491 and 493–495, 491 by itself and the curved set plus 492. Count single rows 001–007, 031–037 and 039. Add 012–020 and 025–029 in the broader screen. [Positions](studies/104-horn/positions.csv) gives one row per target position with an available neighbor, side, screen, design, site and exact object type. The within-field comparison uses all other positions outside the target group with an available neighbor on the same side. The matched comparison checks the same neighbor position on distinct designs of the same site, type and length lacking the target group. [Counts](studies/104-horn/counts.csv) weights by keys, distinct design and position, or distinct design and position within site and type. For each comparison sum the control fractions over eligible site and type groups only. The [restrictions](studies/104-horn/sensitivity.csv) apply to targets and controls equally. Require Fair, Good or Fine, direction R/L and omit disputed M-1813. The square subset uses SEAL:S.
* **Divisions and exchanges.** For [division](studies/104-horn/division.csv) remove both full wedge designs everywhere. Count the two candidate parts as whole designs, then as beginnings or endings with at least one other sign. For [endings](studies/104-horn/endings.csv), restore both and enumerate every complete continuation after 390 003 and 390 004. The strict sample uses SEAL:S, the same three grades and R/L. Two further checks remove 951 or require an identical full field in the second export. [Alternatives](studies/104-horn/alternatives.csv) varies the second sign in every shared frame in the full screened sample.
* **How much overlap to expect.** [Overlap](studies/104-horn/overlap.csv) first counts all competing second-sign pairs sharing an exact ending after any common first sign. For designs starting with 390, form a binary table with second signs as rows and endings as columns. Fix the row and column totals. Count every labeled table once by filling the columns from the largest to the smallest. Track the two target rows separately, weighting choices among other rows of equal remaining capacity by the number of ways to choose them. A column hitting both target rows adds one to the overlap. Assign singleton columns by the multinomial coefficient. Repeat separately within lengths, then within length and third sign, combining the distributions by convolution. The [unit test](../tools/test_horn.py) checks every set of margins on a four by three table against exhaustive enumeration. These are exploratory comparisons for a selected pair. They do not adjust for the search across all pairs.

## Reproduce Study 105

Use the [same two pinned files](#reproduce-the-eleven-tables-for-studies-95-and-96) and Python 3.10 or later. No additional libraries are required.

```sh
python3 tools/test_provenance.py
python3 tools/provenance.py data
```

[The script](../tools/provenance.py) checks ten CSV files. Use `--write` to regenerate them. The [test plan](studies/105-provenance/plan.md) records the order of inspection and analysis. [Source observations](studies/105-provenance/sources.csv) and [corrections](studies/105-provenance/corrections.csv) were entered by hand. Join by source ID and catalogue key, respectively. A blank represents missing or unresolved information. Keep the original values in [records](studies/105-provenance/records.csv) for comparison. In particular the numbers next to H-173 and H-174 there are disputed.

* **Images and counts.** [Triangle](studies/105-provenance/triangle.csv) includes complete and partial fields matching 740, one code, 503 with or without a preceding 400, plus any Gavi field with 503. Ignore punctuation only to identify candidates. Read the original boundaries in the field column. The screened flag uses the baseline field rule. The strict flag here separately marks a complete object with a Fair, Good or Fine reading and R/L direction. The reconstruction flag looks for “reconstruct” in the second export’s notes. These flags cannot detect every editorial restoration.
* **Animal test.** [Animals](studies/105-provenance/animals.csv) requires a screened field and a tablet with Gavi as the first part of its image label. Withhold keys 1612–1615. For the narrower comparison also require the strict object filter and exclude explicit reconstructions. Count distinct fields and keys separately, retaining all qualifying faces even if they lack the triangle.
* **Edge comparison.** Exclude every design containing 503. Repeat with the strict object filter. For each distinct complete field of at least three signs, [deletion](studies/105-provenance/deletion.csv) asks whether removing position one, two or both yields another complete field. [Matches](studies/105-provenance/matches.csv) lists counterparts after removing 400. [Local](studies/105-provenance/local.csv) compares each remainder within site on tablets and seals. Companion fields are other distinct screened fields of a key. No reversal or merging of related codes. An image label excludes blank, dash, None and Mult.
* **Available shorter lines.** For 400 740 T, [controls](studies/105-provenance/controls.csv) compares T to other distinct tails from different opening pairs. Exclude T itself from its control set. Match lengths and optionally site and exact type of the long field. Restrict the second pool to openings with 740 second. For each tail check for 740 T or 400 T anywhere among the complete designs. [Expected](studies/105-provenance/expected.csv) sums the fractions over matched cases. One design can contribute once per local site and type.
* **Exchange comparison.** Among long forms with 740 second, [exchange](studies/105-provenance/exchange.csv) keeps tails after both 400 and other prefixes fixed. Among exclusive tails, multiply the number assigned to 400 by the fraction with a complete 740 T counterpart. [Balance](studies/105-provenance/balance.csv) adds the fixed matches and sums across strata. A variable stratum has exclusive tails of each class with at least one available and one unavailable short form among them. This baseline includes the observed tails in the assignment pool. It reduces the leverage of sparse control sets. [Tests](../tools/test_provenance.py) compare the expectation against exhaustive assignments on a small example and check missing edges, duplicates and cross-site lookup.

## Adding a study

Give each study its own numbered directory. Record what was already known at the time of the prediction. Include the objects and source pages, the count of independent designs, alternative readings, the control, failed predictions and what would change the conclusion. Link corrections to the earlier study so readers can follow the change.
