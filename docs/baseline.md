# Starting at Study 93

[Project overview](../README.md) · [Earlier research index](history.md) · [Progress review](progress.md) · [Study 93](studies/093-discs/) · [Full methods](methods.md)

**Study 93 is the first individual report in this repository. You can reproduce its Indus results from a single public transcription and Python 3.10 or later.** The project numbers preserve the order of the research. The earlier work matters for understanding how we chose a question and which examples we had already seen. You can skip the earlier software and database snapshots.

## What we brought to the discs

The original question was whether brief inscriptions could record economic transactions across languages. We kept alternatives open, including names or titles, ritual signs, emblems, and systems that combine words with numerical or administrative conventions. The first six studies built a graph linking signs, sequences, objects, comparisons and possible meanings. A candidate list of 163 sign profiles included frequency and position alone for many signs. The number of confirmed words was zero.

The [earlier index](history.md) tracks how the question changed. Comparing picture and sign, varying the site, checking whether faces belong together and hiding signs in known texts all exposed ways to overestimate evidence. [The review](progress.md) gives examples. Three lessons matter here.

1. **Count distinct designs when learning order.** A series of identical stamp impressions can make a rare sequence look common. Keep individual finds for tests of physical association.
2. **Preserve the other face.** Two objects can carry the same long field and different marks elsewhere. Keeping only one field loses the contrast.
3. **Look for an independent scale.** A count could indicate an amount, grade or series. Different counts on the same design do not identify the unit. The Sumerian comparison below asks how a genuine arithmetic rule could be recognized.

The opening studies used a secondary export with 5,445 records. Its historical figures were 2,902 clean rows and 1,779 distinct ordered forms in a narrower, direction-known multisign sample. Study 65 introduced a [face-indexed transcription](https://github.com/yajnadevam/lipi/blob/fc8813a52e183d19c441631dc26c33a4dccbea39/src/assets/data/inscriptions.csv). The units and inclusion rules differ. Do not add these totals or infer growth in the ancient corpus by subtraction.

## Reproduce the starting sample

From the repository root, run these commands. The scripts read the source, check its SHA-256 fingerprint and compare the recalculated tables with the published files. The Python standard library suffices. Downloaded inputs stay in the ignored `data/` directory.

```sh
mkdir -p data
curl --fail --location https://raw.githubusercontent.com/yajnadevam/lipi/fc8813a52e183d19c441631dc26c33a4dccbea39/src/assets/data/inscriptions.csv --output data/inscriptions.csv
python3 tools/baseline.py data/inscriptions.csv
```

| What is being counted | Total | Rule |
|---|---:|---|
| Catalogue keys | 4,694 | Group by the part of the row ID before the dot. Exclude key 6000. Take object metadata from the first row. Keys can include duplicates of a physical find. |
| Recorded fields | 5,679 | Retain the separate rows for each key, including damaged text. |
| Clean fields | 3,591 | Require complete = Y and a plus at each end around three-digit codes separated by hyphens. Exclude 000 and 999. |
| Distinct designs | 2,157 | Count each complete sequence once in catalogue order, keeping reversals distinct unless identical. Include single signs. |
| Different sign codes | 637 | Count the codes in those fields. The number of meaningful distinctions remains open. |

**Check a case by hand.** Search the CSV for these four keys, then compare the [original drawings, photographs and excavation references](studies/093-discs/#the-fragments-changed-the-question). Three-digit numbers refer to this digital sign list. They differ from Mahadevan’s sign numbers.

| Catalogue label | Key | Observation in catalogue order |
|---|---:|---|
| H-1922 | 569 | Seven signs around a disc. The other field is `700 032`. Field H94-2247 came from fill or surface debris on Mound ET. |
| H-248 | 1273 | Same seven. The other field is `700 033`. Mound F. [Three sources support excavation number 12538](studies/093-discs/#what-the-excavation-records-let-us-say) over the digital 12588. |
| H-762 | 1654 | Rectangular fragment preserving `320 233 240 798`. |
| H-763 | 1655 | Separate rectangular fragment preserving `400 740 920 320 233`. The [predicted shape and material](studies/093-discs/prediction.md) failed. |

Try seven starting points in both directions. In [orders.csv](studies/093-discs/orders.csv) only **400 740 920 320 233 240 798** keeps both fragments continuous without wrapping. Set all four objects aside. Among 2,156 other distinct complete designs, all six internal pairs recur, and the wraparound 798 → 400 does not. This checks a catalogue order. Neither the original reading direction nor the missing signs on either fragment are established.

## What the checks cover

- [baseline.py](../tools/baseline.py) uses [recount.py](../tools/recount.py) and checks **six tables**. [The evidence guide](studies/093-discs/evidence.md) explains their columns. It also checks the study notes against their stored hashes and the catalogue keys in the manually assessed [readings](studies/093-discs/readings.csv). A checksum cannot date an idea or authenticate an interpretation.
- For the recovery test, hide every rotation and reversal of the test line. Score candidates by supported internal pairs, the product of smoothed pair frequencies, or that product with start and end frequencies. Compare unique wins and ties. The catalogue editors may have used parallels themselves.
- For the other-face comparisons, require complete fields and just one field of 700 plus a tall stroke group. Two historical choices affect subsets. The `sameorder` filter kept only 700-first cases. The `mound` filter assigned any prefix beginning ET to ET, including ETrench. [Study 98](studies/098-harappa/) distinguishes ETrench from ETTrench. Use the later study for geographic inference.
- [Study 99](studies/099-size/) demonstrates the risk of counting the same find twice. The scripts preserve the historical data and report sensitivity checks separately.

## Optional independent comparison with accounting texts

To reproduce the remaining **two calculated tables** in Study 93, download the pinned [CDLI Ur III corpus](https://github.com/cdli-gh/mtaac_cdli_ur3_corpus/tree/8de9ca283f7bf9308928c4dd707b3a9b720e7491) once, about 308 MiB. Read it directly as a ZIP.

```sh
curl --fail --location https://codeload.github.com/cdli-gh/mtaac_cdli_ur3_corpus/zip/8de9ca283f7bf9308928c4dd707b3a9b720e7491 --output data/cdli.zip
python3 tools/accounts.py data/cdli.zip
```

[accounts.py](../tools/accounts.py) reconstructs [63 selected accounts](studies/093-discs/accounts.csv) and [the control results](studies/093-discs/grain_test.csv). Multiplying the allocations by the counts recovers 58 totals. The selection favours simple records with explicit totals. There is no equivalent independent total on the two discs. The test supplies a standard of evidence for a numerical interpretation, without assigning a Sumerian unit to an Indus mark.

The downloadable repository includes the study reports from 93 onward, observations, code and results. The [knowledge graph](../graph/) includes the historical records and links to the published studies. The earlier notebooks and large source archives remain separate. The replay above covers the published calculations. Inspection of the physical evidence still requires the cited plates and excavation reports.
