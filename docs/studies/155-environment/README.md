# Study 155 · When does a fish mean fish?

[Study plan](plan.md) · [Context and readings](environment.csv) · [Sources](sources.csv) · [Neon queries](replicate.sql) · [Reproduction](../../methods.md#study-155)

**On seals, a fish variant helps predict the height of two adjacent strokes. The sign beyond the strokes predicts it about as well, even when learned from inscriptions with no fish.** This gives us a way to test where a group of signs begins and ends. It gives no reliable reading of a fish as a commodity, a name or a sound.

The project owner supplied four exploratory comparisons. We reproduced the Sumerian word counts, reconstructed a slightly different Indus sample, checked the cited parallels and revisited the peak and tree study. The tests below use the three named development sites and readable controls. The 100 reserved sites remain outside the analysis. The pre-existing Sumerian totals are reported separately from the subset that maps to development. No tuning against a reserved score.

## Which neighbour goes with the strokes?

![Catalogue shapes 220 and 240 and the proportions of short and tall pairs among 51 seal designs](pairs.svg)

Start with a seal from [First Street, Mohenjo-daro](https://archive.org/details/in.gov.ignca.18225/page/n411/mode/1up). On [M-199](https://ignca.gov.in/Asi_data/76884.pdf#page=90) the pair sits between the forked fish shape and a marked diamond. A second seal changes just the outer sign. The same fish and stroke group occurs on tablets in another city. Numbers here are sign identifiers. Spaces follow catalogue transcription, without word boundaries.

| Object | Catalogue field | What the excavation contributes |
|---|---|---|
| M-199 | 090 740 100 415 **240 002** 861 | DK 8494, First Street (1), −20.3 ft |
| M-1746 | 090 740 100 415 **240 002** 817 | DK 3693, Block 7, House II, [Room 88](https://archive.org/details/in.gov.ignca.18225/page/n401/mode/1up), −10.8 ft |
| M-1726 | 740 615 495 **240 002** 861 | DK 3472, same house, [Room 87](https://archive.org/details/in.gov.ignca.18225/page/n394/mode/1up), −5.6 ft, different catalogue period |
| H-806 | 740 482 **240 002** 861 | Trench I, stratum IV, twisted clay tablet. The first face is faint. |
| H-697 | 740 904 **240 002** 817 | Field 10965, spoil. The comparison piece cannot supply a room. |
| H-231 | 520 220 **240 002** 820 | Faience 11381 found [while clearing a jar stand](https://archive.org/details/in.gov.ignca.18220/page/n153/mode/1up). No identified contents. The first fish is disputed in [Study 112](../112-stand/). |

The two rooms do not establish a common deposit. The [complete register for these examples](objects.csv) includes second fields and damaged material. H-231 has two fish signs so it is excluded from the single-variant statistics. [H-719](../137-spacing/) offers a clue to segmentation. The group **002 861** occurs without a fish and is set apart from four lower strokes. We should consider both `[240 002] [861]` and `[240] [002 861]`, as well as a longer fixed expression.

### Predict a hidden pair

This follow-up was designed **after** inspecting the contacts. Keep seals with exactly one fish (220 or 240 for this comparison), exactly one touching stroke token, and that token either short 002 or tall 032. Other strokes can occur farther away. With 240 the pair is short on 23 of 23 seals. With 220 it is short on 8 of 28. Comparing within sites gives a small nominal probability under label exchange. Requiring the **same sign beyond the pair** as well as the same site leaves **zero** groups varying in both predictor and outcome. There is no controlled contrast left. A value of one in that row of [position.csv](position.csv) means no information.

We hid the pair and took turns leaving out each development site. For every test seal, use the majority pair from the other two sites in three ways.

* The baseline uses all eligible fish cases.
* The fish rule uses the same variant.
* The outside rule uses **only seals with no fish anywhere**. Count a pair next to the same outer neighbour, including a boundary, with a real sign on the other side where the fish would be. Allow either direction. Count at most one vote per design, neighbour and pair type. Ties and unseen neighbours receive no prediction.

| Site being predicted | Baseline | Fish rule | Outside rule | Abstentions by outside rule |
|---|---:|---:|---:|---:|
| Harappa | 6/9 | 6/9 | 6/7 | 2 |
| Lothal | 1/2 | 2/2 | 1/2 | 0 |
| Mohenjo-daro | 24/40 | 35/40 | 27/29 | 11 |
| All available | 31/51 | 43/51 | 34/38 | 13 |
| Only where both answer | | **32/38** | **34/38** | 0 |

Of ten disagreements the outside rule wins six and the fish rule four. The larger field inventory gives 31/37 and 33/37 on common cases. Many designs share endings, and 40 of 51 came from one city. These are exploratory prediction scores on related formulas. We have no basis to prefer one rule decisively. [Every choice](choices.csv) · [Every prediction and training count](predictions.csv)

## Does the whole fish family avoid numbers?

**This depends on the comparison.** The project owner's [original figures](reported.csv) refer to 1,488 site, carrier and sequence combinations. Seals with and without fish had 61% and 56% strokes respectively, tablets 31% and 45%. Our [catalogue manifest](catalog.csv) starts from 2,200 clean records at Harappa, Lothal and Mohenjo-daro, one template per record. Merge reversals and duplicate sequences within site and medium. This yields **1,514** designs. The precise source of the difference is unknown without the first manifest. The two analyses overlap and are not independent replications.

| Population | Carrier | Observed with both | Expected from length, site and carrier | Expected with fish positions occupied |
|---|---|---:|---:|---:|
| Supplied | Seals | 257 | 316 | — |
| Supplied | Tablets | 22 | 31 | — |
| Catalogue | Seals | 274/456 | 307.67 | 261.47 |
| Catalogue | Tablets | 23/75 | 30.88 | 24.18 |
| More surfaces from Study 152 | Seals | 277/463 | 310.12 | 263.76 |
| More surfaces from Study 152 | Tablets | 37/140 | 56.83 | 44.84 |

The catalogue comparison without fish is 398/742 seals and 99/241 tablets. The first expectation sums the number of fish designs times the fraction of marked designs in each stratum. But a fish uses up a position. In a two-sign text with one fish, only one slot can take a stroke. The second expectation keeps every fish fixed and distributes the observed stroke tokens over the remaining positions without replacement. Given `N` free positions across the stratum, `K` stroke tokens and `d` free positions in this text, the probability of a stroke is `1 − C(N−K,d)/C(N,d)`.

The models also differ in how they treat clustering of strokes within texts. Neither is a model of syntax. The apparent deficit on seals reverses under the second comparison. Adding candidate tallies 016, 017 and 055 gives 289 versus 319.66 or 273.33 on seals, 24 versus 32.73 or 25.67 on tablets. No value is assigned to a stroke. [All sensitivity settings](aggregate.csv)

### Which fish differs?

We screened all **20 variants** separately on each medium. Only texts with one fish enter comparisons between variants. Match site, exact length and carrier, condition on variant and marked-line totals, then convolve the hypergeometric distributions. No variant has a distinctive rate of stroke presence after Holm correction across 40 tests. Rare variants often afford no comparison.

A different test asks about immediate contact **given both types occur**. Keep the fish position and number of strokes fixed in each text. Redistribute the strokes uniformly over non-fish positions. The exact probability of at least one contact follows the same formula above with the adjacent positions as targets. Combine independent line probabilities and double the smaller inclusive tail. Correct the 40 contact tests separately.

| Seal variant | Mixed designs touching | Uniform placement expectation | Adjusted p | Matched against other fish in equivalent positions |
|---|---:|---:|---:|---:|
| 220 | 45/62 | 32.69 | .037 | 22 against 21.26 in 33 informative designs |
| 240 | 32/42 | 19.73 | .0043 | 19 against 19.87 in 28 informative designs |

No tablet variant passes the correction. In the final column we retain real stroke placement and exchange fish identities within site, medium, length, stroke count and distance of the fish from the nearer end. Neither shape is unusual there. This tests whether a variant differs from its peers, a different question from random placement.

For 240 the uniform-placement effect persists in fair or better fields. Remove lines containing 002 and just 8/12 touch against 5.79 expected. Of 24 contacts with 002, 15 have 817, 820 or 861 beyond the pair. Removing lines with those common pairs leaves 17/24 against 11.97. For 220, removing lines with 032 leaves 25/41 against 21.01. These are post hoc exclusions. [Variant tests](variants.csv) · [Individual fields](fish.csv) · [Exclusions](sensitivity.csv)

## A direct test of archaeological setting

At Harappa, [one deposit has unusually good evidence of stored grain](https://www.frontiersin.org/journals/environmental-archaeology/articles/10.3389/fearc.2025.1510394/full). The burned bin in Trench 42 and associated wash layers yielded charred hulled barley. Section 3.2 places the material around 1900–1700 BCE, Periods 4/5. The single tablet in our inventory labelled ABTrench 42, **H-1986**, carries 033 700, the reverse of the group on H-231. The catalogue assigns it to **3C**. A shared trench is insufficient to link the tablet to that grain. The other field is broken.

Mound F offers a different trap. The area label “granary” persists even though [re-excavation failed to identify evidence of food storage](https://www.harappa.com/answers/have-recent-exavations-provided-more-clues-so-called-granaries-what-was-their-purpose). We tested the **area label** itself. From 2,717 fields on 1,921 Harappa catalogue records, compare the two spellings `FGranary` and `FGranery` with named `FTrench` labels. Count a record once if it has any usable complete field. Exclude unknown and mound-only labels from this comparison.

| Target | Area tablets | Trench tablets | Area seals | Trench seals |
|---|---:|---:|---:|---:|
| Any fish sign | 14/41 | 41/175 | 5/21 | 30/77 |
| 240 | 2/41 | 17/175 | 1/21 | 11/77 |
| Exact 700 033 field in either order | 5/41 | 53/175 | 0/21 | 2/77 |

No reliable concentration survives matching by carrier subtype or by subtype and sorted lengths of complete fields. For the pair on tablets the second comparison gives 5 versus 5.06 expected in only 13 informative records. We corrected the 12 exploratory tests together. Different recovery histories, uncertain area boundaries, repeated designs, time mixing and missing fields limit the comparison. A zero here means no observed match on the retained fields. [Harappa records](harappa.csv) · [All area totals](areas.csv) · [Spatial tests](spatial.csv)

Fish remains are reported at all three sites. A Harappa spine was only tentatively identified as *Rita rita*. The [old Ravi course](https://whc.unesco.org/en/tentativelists/1878/) and [reconstructed Sabarmati connection at Lothal](https://www.sciencedirect.com/science/article/pii/S0305440324001146) document plausible access to water. None of these observations identifies the contents associated with a particular inscription. Likewise [Kenoyer's local elites](https://southasia.wisc.edu/wp-content/uploads/sites/198/2025/02/Kenoyer2006_CulturesSocietiesIndusTrad.pdf#page=11) and [Green's collective governance](https://www.frontiersin.org/journals/political-science/articles/10.3389/fpos.2022.823071/full) are interpretations at a regional scale. They cannot identify a royal estate or owner for an individual find.

## What people recorded on different parts of the same object

**All nine supplied counts reproduce in Neon.** Of 371 registered Sumerian documents, 347 contribute the 4,321 lines, 2,039 of which contain a token tagged NUMBER. The machine tags are heuristic. A match is a whole transliterated token. The last column splits legend titles on spaces, slashes and hyphens. Forms in personal names can match.

| Form and working gloss | Number on line | Documents with form | Immediately preceding number | Components in 202 legends |
|---|---:|---:|---:|---:|
| ku6 · fish | 33/33 | 12 | 28 | 0 |
| ab2 · cow | 16/17 | 9 | 15 | 0 |
| udu · sheep | 231/244 | 72 | 228 | 0 |
| gu4 · ox | 65/71 | 31 | 55 | 2 |
| sze · barley or grain | 134/163 | 68 | 112 | 0 |
| i7 · river | 3/13 | 8 | 0 | 1 |
| e2 · house | 7/46 | 33 | 1 | 10 |
| a-sza3 · field | 5/41 | 23 | 0 | 0 |
| ki · place or source expression | 13/225 | 170 | 2 | 5 |

The same form can do different jobs. Of lines carrying `sze` tagged GOODS, 73/99 have a numeral. With UNIT the figure is 61/64. The assignments need review. In [P134329](https://cdli.earth/artifacts/134329) a grain occurs with silver and a shekel, consistent with a small [weight](https://oracc.museum.upenn.edu/doc/help/editinginatf/metrology/metrologicaltables/index.html). In [P100883](https://cdli.earth/artifacts/100883) `ki` occurs with personal source expressions ending in `-ta`. A single English gloss can misclassify either line.

**The paired test is more informative about document function.** The older graph preserves 315 transactions with a selected good following numerical notation and a seal legend on the same document. In **0 of 315** does that selected form recur as a component in the attached legend. The development-only check is 0 of 143, spanning 105 distinct legends. These are selected two-to-four-line legends with a single seal, a matching personal reference and a `dumu` parentage ending. The result demonstrates a difference between two parts of the selected documents. It cannot estimate the proportion of all seals used for identification. [Paired counts](paired.csv)

Of the older 371 document IDs, 89 map to the development inventory and 77 contribute 873 lines. The others are unclassified for this check. Within those 873 lines, both fish occurrences are on [P121584](https://cdli.earth/artifacts/121584) at Nippur. One has `hal` between number and fish. Thus even a 100% rate can rest on one document. [Development witnesses](lines.csv) · [All counts](sumerian.csv)

## What a readable object can tell us

* **Linear B.** In 3,315 usable Knossos identifiers, a positive integer immediately follows OVISm on 424/580 and OVISf on 217/294. An integer also **precedes** OVISf on 172. [Co 903, note 39](https://ricerca.unich.it/retrieve/e4233f15-f7db-2860-e053-6605fe0a460a/LSS1_Consani_PerfectFitLinearB.pdf#page=18) illustrates the danger. In `OVISm 60 OVISf 270`, assigning the nearest preceding number to the female sheep would give 60 instead of 270. The [machine-readable compilation](https://github.com/InsiderPhD/Linear-B-Dataset) is a secondary transcription. Normalize whitespace in `original`, group by identifier, exclude seven conflicting and four empty identifiers from 3,326. Only literal animal tokens and undamaged positive integer strings count. These are whole records, unlike the Sumerian lines. [Counts](linearb.csv) · [Token positions](animals.csv)
* **Egyptian.** The [scarab of Senkamanisken](https://www.metmuseum.org/art/collection/search/553410) carries a duck and sun disk. The duck supplies a sound in `sꜣ Rꜥ`, [fils de Rê](https://lms.fun-mooc.fr/asset-v1%3Aulg%2B108024%2Bsession01%2Btype%40asset%2Bblock/6.7_Bilite_res.pdf#page=7), “son of Re.” The [Met's guide](https://resources.metmuseum.org/resources/metpublications/pdf/The_Art_of_Ancient_Egypt_A_Resource_for_Educators.pdf#page=48) separately explains a beetle sign for coming into existence. A stronger control for contents is [amphora JE 62.313](https://www.sciencedirect.com/science/article/pii/S0305440305002499). Its `irp` label indicates wine. Residue analysis independently supports red wine. The label alone would not supply the colour.
* **Early Chinese.** On a [deer skull from Xiaotun](https://museum.sinica.edu.tw/collection/32/item/270/), the [museum quotes](https://museum.sinica.edu.tw/en/knowledge-base/item/113/) 己亥王田于羌, a royal hunt at Qiang on jihai. That excerpt omits 鹿, deer. A separate witness, 《合集》10370, explicitly has 鹿百六十二, 162 deer. A [third object](https://asia.si.edu/wp-content/uploads/2020/06/O2-S2012.9.445-Inscribed-tortoiseshell-FA.pdf#page=1) records two rain questions and twenty deer. The material, the subject and the wording can vary independently.
* **Sumerian and the peaks.** [ePSD2](https://oracc.museum.upenn.edu/epsd2/sux/o0032654) lists mountains, foreign land, east and underworld under `kur`. A dictionary cannot establish which sense came first. [Study 123](../123-tree/) found plant imagery on 4/4 designs with peaks and 11/200 without, falling to 2/2 and 8/161 at fair or better. H-2021 combines peaks, 240 and a tree on one prism from fill. [Study 125](../125-axe/) demonstrates how clustering can follow the design itself. Neither a named mountain nor a land category follows from these comparisons.

These cases establish possible mechanisms. They cannot tell us a percentage of original meanings that survived. That would require independently identified early referents, dated later usages, repeated samples of each document type and competing readings retained in the denominator.

## What would change the reading?

The next useful object would separate the competing explanations. Look for a clear impression or broken line preserving the outer sign and the **height** of a pair whose neighbours make opposite predictions. Record spacing and line breaks before scoring. To test a commodity meaning, match repeated impressions from the same seal to independently identified vessel contents, then compare the same product across issuers. A sign following the contents across issuers would favour a product. A sign following one issuer across contents would favour identity. A sound proposal needs an independent linguistic constraint. [Parpola's six and fish proposal](https://www.harappa.com/sites/default/files/pdf/Parpola-2010-Coimbatore.pdf#page=16) and [Mahadevan's related variants](https://www.harappa.com/sites/default/files/pdf/The%20Indus%20Fish%20Swam%20in%20the%20Great%20Bath.pdf#page=8) remain alternatives. Freeze those predictions and exclusions before any reserved-site scoring.
