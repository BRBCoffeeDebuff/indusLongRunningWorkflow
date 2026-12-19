# Egyptian hieroglyphs and Tamil signs

[Open the graph guide](../README.md) · [Download the viewer](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/graph/explore.zip) · [Browse the characters](glyphs.csv) · [Check every comparison](scores.csv)

**Three Indus drawings have repeatable visual matches with Old Tamil letters.** In the viewer, choose **Tamil match** to follow Indus 311 to Old Tamil RRA and then to the later Tamil letter ற. The first link is a resemblance. The second records corresponding functions in two forms of writing Tamil.

| Indus drawing | Old Tamil character | Later Tamil counterpart | Cosines in the two renderings |
|---|---|---|---|
| [311](https://github.com/tejesh-raut/indus-valley-script/blob/8dc5837469bc6694c05f9b310eee90b08399df9e/icit/full/S311.jpg) | 𑀶 RRA | ற | 0.75234 / 0.75499 |
| [416](https://github.com/tejesh-raut/indus-valley-script/blob/8dc5837469bc6694c05f9b310eee90b08399df9e/icit/full/S416.jpg) | 𑀵 LLLA | ழ | 0.71797 / 0.71849 |
| [445](https://github.com/tejesh-raut/indus-valley-script/blob/8dc5837469bc6694c05f9b310eee90b08399df9e/icit/full/S445.jpg) | 𑀷 NNNA | ன | 0.71589 / 0.72641 |

**The result gives no reason to read these sounds into the Indus inscriptions.** The [Unicode account of Old Tamil Brahmi](https://www.unicode.org/versions/Unicode17.0.0/core-spec/chapter-14/) places its use in the last centuries BCE, more than 1,500 years after the urban Harappan period. Modern font outlines are only proxies for historical handwriting.

## What changed on the Egyptian side

Choose **Egyptian W021** in the viewer. Follow **unicode entry** to inspect the character or choose **visual candidate** to see the existing Indus comparisons. The historical graph already had 1,071 numbered Egyptian signs and 2,145 shape comparisons from 715 Indus signs. Those links reach 443 distinct Egyptian signs. They retain the original scores.

The [Unicode Egyptian Hieroglyph Database](https://www.unicode.org/reports/tr57/) supplies reference data for all 1,072 characters in the [original Egyptian Hieroglyphs block](https://www.unicode.org/versions/Unicode17.0.0/core-spec/chapter-11/), U+13000–U+1342F. Z016H had no earlier node. Its reference entry has no inferred Indus match. This release excludes the later Extended-A block. Within the selected block, 932 entries have a description, 991 have a function and 897 have a function value. We preserve missing fields.

For example, the highest historical Egyptian match for **Indus 798** is 𓏉 W021, two wine jars bound together. It acts as a classifier for wine in Egyptian. The other two matches include A006B, whose function is blank here, and O050, a threshing floor. None of these labels identifies the contents of a Harappan vessel. Even among the simpler strokes, the top Egyptian match for 031 carries the value one, while 033 leads to a sign for nine.

## Which Tamil links passed the test?

We included every assigned character in the [Tamil and Tamil Supplement blocks](https://www.unicode.org/versions/Unicode17.0.0/core-spec/chapter-12/) and the nine characters explicitly named Old Tamil in the [Brahmi block](https://www.unicode.org/versions/Unicode17.0.0/core-spec/chapter-14/). The nine cover Tamil-specific letters and marks. A full Tamil-Brahmi inscription can also use letters shared with other Brahmi traditions. All nine are linked to corresponding later Tamil characters by letter or mark function.

| Reference set | Characters | Standalone shapes tested | Upright pairs | Reflected pairs |
|---|---:|---:|---:|---:|
| Tamil | 72 | 58 | 7 | 7 |
| Tamil Supplement, including units and fractions | 51 | 51 | 9 | 12 |
| Old Tamil extensions in Brahmi | 9 | 6 | 3 | 4 |
| **Total** | **132** | **115** | **19** | **23** |

1. Take all 715 ICIT drawings, including variants. Omit the 17 combining marks from isolated shape tests. Pool all 115 remaining characters in a single search.
2. Use the [Study 100 image comparison](../../tools/visual_transfer.py) to center, scale and blur each shape. Compare their normalized pixel vectors by cosine. A score measures outline similarity in this representation.
3. Render at 192 and 144 pixels. The Tamil block changes from Noto Sans Tamil to Noto Serif Tamil. The supplement and Brahmi each use the same typeface at two sizes. Those tests measure size sensitivity only. The first item in catalogue or code point order breaks ties.
4. Keep a pair only if each sign is the other's nearest neighbor in both renderings. Only the 19 upright pairs get a `tamil_shape_candidate` link. In [scores.csv](scores.csv), `first` and `second` denote the two renderings. Each row records the winner, even when the pair failed the test.
5. Repeat after reflecting the normalized Indus drawings horizontally. The reflected comparison produces more pairs overall. Reflection tests sensitivity to orientation. Symmetry and reversed seal impressions limit this control, and it supplies no probability of common origin.

Two checks illustrate the limits. The eight available Indus codes from 031 through 039 omit 038. None selected a corresponding Tamil numeral in either upright rendering. Indus 798 chose Tamil KA in one rendering and the digit five in the other, so it received no Tamil shape link. The KA resemblance seen in [Linear B](../../docs/studies/100-comparison/) therefore gains no stable support here.

## Query the links in PostgreSQL

Run these in the graph database. The first query returns the three rows above. The second retrieves the Egyptian comparisons for 798. See the [PostgreSQL guide](../postgres.md) for the table layout.

```sql
SELECT e.src, n.properties->>'glyph' AS early, n.properties->>'name' AS name,
       t.properties->>'glyph' AS later
FROM kg.edges e JOIN kg.nodes n ON n.id=e.dst
JOIN kg.edges c ON c.src=n.id AND c.kind='tamil_counterpart'
JOIN kg.nodes t ON t.id=c.dst
WHERE e.kind='tamil_shape_candidate' ORDER BY e.src;
```

```sql
SELECT e.dst, g.properties->>'glyph' AS glyph,
       g.properties->>'kEH_Desc' AS depiction, g.properties->>'kEH_Func' AS egyptian_use
FROM kg.edges e JOIN kg.edges r ON r.src=e.dst AND r.kind='unicode_entry'
JOIN kg.nodes g ON g.id=r.dst
WHERE e.src='Indus:798' AND e.kind='visual_candidate'
ORDER BY (e.properties->>'similarity')::numeric DESC;
```

## Reproduce

The [inputs](inputs.csv) pin both Unicode 17.0 files, four font files and the Indus drawings by SHA-256. [Unicode License v3](UNICODE-LICENSE.txt) applies to the Unicode data. The [Unikemet file](https://www.unicode.org/Public/17.0.0/ucd/Unikemet.txt) distinguishes appearance (`kEH_Desc`), function (`kEH_Func`) and function value (`kEH_FVal`). These are properties of the Egyptian reference sign. Use the code point and name when a font cannot display a character.

From the repository root, use Python 3.11+ with NumPy, SciPy and Pillow. The release used Python 3.12, NumPy 2.3.5, SciPy 1.17.0 and Pillow 13.0.0. Rasterization can vary by FreeType version. The first command fetches missing inputs and checks the two CSV files. The second checks the graph relationships offline.

```sh
python3 tools/script_references.py data/script-inputs --fetch
python3 -m unittest discover -s tools -p test_script_references.py
```

For a reviewed rebuild, pass `--write` to the first command, then review changes against Neon. The [proposal builder](../README.md#provenance-and-updates) reads the two CSVs. Apply accepted changes in Neon before generating a new public export.
