# Evidence for the disc study

[Return to study 93](README.md) · [Source and counting conventions](../../methods.md)

The original [plan](plan.md), [H-763 prediction](prediction.md) and [subsequent order test](ring.md) record which examples had already been inspected. The [checksums](plan.sha256) preserve the text of these notes. They provide no external timestamp.

| Files | What to inspect |
|---|---|
| [Fourteen orders](orders.csv) | Every cut and direction. The six counts refer to adjacent transitions in catalogue order. A 1 in a fragment column means the entire surviving fragment fits without wrapping. |
| [Transitions](seams.csv) and [ranks](ranking.csv) | The six internal pairs and the potential wraparound. “supported” counts pairs seen at least once. “product” multiplies frequencies plus one. “with_edges” includes starts and ends. “no_long” omits other lines containing a matching four-sign span. |
| [Order recovery](recovery.csv) | Unique wins, ties and chance totals for other lines. “chance” sums one divided by the number of candidate orders for each design. |
| [Changing marks](contrasts.csv) | “two” and “three” count inscription fields. “bare” holds the other text fixed. “physical” also matches production technique, outline, cross section and material. “mirror” allows the companion field to be reversed. |
| [Bearer designs](rates.csv) | The column called “persons” is the assumed labour count under test. It is three in every row. No headcount was independently observed. |
| [Sumerian examples](accounts.csv) and [checks](grain_test.csv) | Each row gives the calculation in sila and a CDLI link. “first” selects one record for each distinct input list. The five discrepancies are included. |
| [Interpretations](readings.csv) | Each claim, counterexample and confidence assessment. Keys identify records in the digital source. Every confirmed word field remains blank. |

The account comparison uses the [CDLI Ur III transliterations](https://github.com/cdli-gh/mtaac_cdli_ur3_corpus/tree/8de9ca283f7bf9308928c4dd707b3a9b720e7491). The calculation converts one gur to 300 sila, one barig to 60 and one ban to 10. The parser selected accounts with explicit integral allocations and an identifiable total. That selection favours simpler records.

[Reproduce the eight calculated tables](../../baseline.md) with the transcription for the first six and the CDLI archive for the last two. The interpretations in readings.csv are manual judgments.
