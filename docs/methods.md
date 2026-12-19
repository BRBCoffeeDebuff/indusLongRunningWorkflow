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

## Reproduce the four comparison tables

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

## Adding a study

Give each study its own numbered directory. Record what was already known at the time of the prediction. Include the objects and source pages, the count of independent designs, alternative readings, the control, failed predictions and what would change the conclusion. Link corrections to the earlier study so readers can follow the change.
