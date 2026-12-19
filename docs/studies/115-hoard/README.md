# Study 115 · Two broken tablets and the Harappa hoard

[Illustrated report](../../hoard.pdf) · [Plan and prior observations](plan.md) · [Tablet register](register.csv) · [Source pages](sources.csv) · [Methods](../../methods.md#reproduce-study-115) · [Code](../../../tools/hoard.py)

**On H-2150 look for an arrow before the fish and comb, and for an X after two tall strokes on the other face.** Two complete Harappa transcriptions fit that reconstruction. The arrow has the stronger case. A second fragment, H-2151, preserves signs at just the positions missing on H-2150. Each could be a separate occurrence of the same two-sided design. We have no evidence that the pieces physically join.

![Two complete readings above H-2150 and H-2151. Proposed signs are in dashed frames.](../../figures/hoard-fragments.svg)

The shapes are mnemonics. The drawings use catalogue order and put corresponding faces together. The sizes of the gaps are unknown. The reconstruction predicts sign shapes, with no established word or quantity attached to any of them.

## What survives and what to check

| Object | First group | Other group | Next physical check |
|---|---|---|---|
| H-941 and H-2149 | 520 220 415 | 590 032 645 003 | Confirm the Mound E reading from an image independent of the catalogue |
| H-2150 | **[520]** 220 415 | 590 032 **[645 003]** | Look for a shaft and triangular head by the fish, and intersecting diagonals beyond the tall strokes |
| H-2151 | 520 **[220 415]** | **[590 032]** 645 003 | Look for the outline of a plain fish beside the arrow and tall strokes beside the X |

Brackets give the proposed additions **if the whole design recurred**. The first missing sign beside the break has priority. An intact edge, insufficient room or a different mark would count against the reconstruction. In particular, a fish beside the tall strokes on H-2150 would favor another sequence. A new image could be inconclusive if the break took every trace.

* **Mound F.** Vats describes find 2703 near the south end of a narrow trench outside the eastern buttresses of the building called the Great Granary. A vase lay nearer the centre. See [pp. 44](https://archive.org/details/in.gov.ignca.18220/page/n70/mode/1up) [and 45](https://archive.org/details/in.gov.ignca.18220/page/n71/mode/1up), [plate XCVI, 464](https://archive.org/details/in.gov.ignca.9842/page/n199/mode/1up), [CISI II, H-941](https://archive.org/details/TheIndusScript.TextConcordanceAndTablesIravathanMahadevan/Corpus%20of%20Indus%20Seals%20and%20Inscriptions.%20Collections%20in%20Pakistan/page/n374/mode/1up) and [Mahadevan 4464](https://archive.org/details/TheIndusScript.TextConcordanceAndTablesIravathanMahadevan/The%20Indus%20Script.%20Text%2C%20Concordance%20and%20Tables%20-Iravathan%20Mahadevan/page/n124/mode/1up). These are records of one object. Vats called such objects tiny seals. The digital corpus classifies this one as an incised tablet. It records Stratum V and dimensions of 14 × 7.1 mm. There is no direct connection to a vessel or to grain.
* **Mound E.** The catalogue gives 14.3 × 8.2 × 3 mm for H-2149 and 3.2 mm thickness for H-2150. Both are assigned to Trench 11, Period 3B. H-2151 has a broader 3B/C assignment. All four are recorded as rectangular steatite. The [register](register.csv) gives the Harappa Archaeological Research Project figure references for the three Mound E finds. I have not verified those illustrations. Both fragments and H-941 have Poor text grades. H-2149 is Fair. The catalogue itself cross-references the two complete readings and the pairing was identified in the earlier research.

## Does each face help?

[One cue at a time](alternatives.csv), allowing partial records and counting fields with a known adjacent sign, gives a surprisingly different picture from [complete pairs alone](fragments.csv).

| Surviving edge | What appears beside it on other Harappa tablets? |
|---|---|
| Ending with fish and comb, 220 415 | 16 of 17 fields have the arrow 520. H-1992 contributes two faces. The exception, H-2145, has 074, a distinction discussed in [Study 98](../098-harappa/). |
| Beginning with box and two tall strokes, 590 032 | Two continue with X and two with fish. The latter, H-2193 and H-2194, have a different ending on the other side, 242 235. [Meadow and Kenoyer's drawings](https://www.harappa.com/sites/default/files/pdf/Kenoyer1997_Excavations%20at%20Harappa%201994-1995%20New%20Perspective.pdf#page=20) and [find list](https://www.harappa.com/sites/default/files/pdf/Kenoyer1997_Excavations%20at%20Harappa%201994-1995%20New%20Perspective.pdf#page=21) place one in a dump and the other in street deposits. Both are hard to read. |
| Beginning with arrow, 520 | The plain fish occurs 22 times. A different fish form, 240, is more frequent at 34. |
| Ending with X and three short strokes, 645 003 | Both readable examples have 032 immediately before the X. They are the two complete parallels above. |

I tested both assignments of faces on **409 Harappa tablets with two complete, unambiguous fields**. The arrow start alone permits 24 designs and the fish-comb ending alone permits ten. Each cue on the box side already singles out H-941 and H-2149 in this restricted set. The second face checks agreement. It helps rule out the fish alternative when damaged records are included. Allowing the partly preserved side marked uncertain to be complete gives the same two matches. Requiring at least Fair leaves H-2149 alone.

## How often would this work?

[Rao and colleagues](https://pubmed.ncbi.nlm.nih.gov/19666571/) showed how to test missing signs from sequence context. Here the unit is the **pair of faces**. I hid part of each complete inscription and looked for the remaining edges on other tablets. One trial is one eligible assignment of faces. Some tablets supply two trials. [All simulations](masking.csv) include failures and cases with no answer.

| Visible start and opposite ending | Trials | At least one match | Correct whole design when only one design fits | Same, with at least two matching records |
|---|---:|---:|---:|---:|
| Two and two signs, like H-2150 | 156 | 93 | 69/75 | 45/47 |
| One and two signs, like H-2151 | 424 | 254 | 91/143 | 45/53 |

The last column is a follow-up matching the support we saw here. Its denominator is small and the design repeats make the trials dependent. For incised tablets alone the last column becomes 22/23 and 19/22. These fractions describe a selected subset of artificial breaks. They cannot be used as probabilities that these two restorations are right.

**What if the original design is missing from the collection?** I excluded every copy of the hidden pair. By construction the full design cannot be retrieved. The meaningful score is now the pair of signs immediately beside the two breaks. For the longer pattern there were 19 unanimous predictions in 156 trials and eight correct. For the shorter pattern there were 90 in 424 and 21 correct. This method works best when it recognizes a copy. I would prioritize the arrow on H-2150 and treat the full H-2151 restoration with more caution.

## Why look at these tablets in a study of tools?

[Study 114](../114-metal/) found that three possible matches to an inscription at Mohenjo-daro were on tin-rich implements. Only one inscription was secure. [Parpola, p. 117](https://sindhilanguagelibrary.com/assets/documents/pdf/647f088f1fff3.pdf#page=135) discusses a Harappa dagger and axe as bronze and a possible powerful owner. I looked for a link between marks and measured metal at Harappa before following the marks onto tablets.

[Vats, p. 85](https://archive.org/details/in.gov.ignca.18220/page/n111/mode/1up) locates jar 277 on Mound F, Trench I, square M11/15, Stratum III, 5 ft 9 in below the surface. The copper jar had a sooty underside and a dish for a lid. The excavator could connect it to no building. Fifteen feet east lay **a separate find** of six seals, nine cubical chert weights and other items. The [photograph captions on plate XXII](https://archive.org/details/in.gov.ignca.9842/page/n55/mode/1up) assign the seals and weights to Stratum IV and the jar to III. The [digital seal records](seals.csv) assign the seals to III. The layer comparison below follows those records. Proximity alone cannot establish one owner, a workshop, a warehouse, an elite residence or a ruler.

### Which dagger is it?

![The two edges of dagger 25 compared with the two photographs, scaled to the same length.](../../figures/hoard-blades.svg)

[The excavation account](https://archive.org/details/in.gov.ignca.18220/page/n113/mode/1up) and [drawing no. 5](https://archive.org/details/in.gov.ignca.9842/page/n251/mode/1up) give three marks on dagger 25, 277f/7. The broken [axe no. 16](https://archive.org/details/in.gov.ignca.18220/page/n112/mode/1up), 277a/12, has two surviving marks. [Mahadevan 4901 and 4902](https://archive.org/details/TheIndusScript.TextConcordanceAndTablesIravathanMahadevan/The%20Indus%20Script.%20Text%2C%20Concordance%20and%20Tables%20-Iravathan%20Mahadevan/page/n140/mode/1up) and the [working concordance](readings.csv) suggest a shared 930 632, with 920 on the dagger. Matching the axe signs depends on that attribution. Two faintly inscribed daggers, nos. 29 and 30, supply no reliable extra reading here.

[The two photographs](https://ignca.gov.in/Asi_data/76884.pdf#page=273) create a problem. The [register](https://ignca.gov.in/Asi_data/76884.pdf#page=408) assigns H-380 to Hardwar, Pu.S.62, with no field number, and H-381 to the National Museum, Delhi, with a field entry printed like 277 F a7. The light blade, H-381 on the page, appears to carry the painted number for the Hardwar entry. The two digital files disagree on its last sign. Only the first two are clear to me. A caption or register mix-up is possible.

I compared each photograph with **all nine dagger profiles** on [plate CXXIII](https://archive.org/details/in.gov.ignca.9842/page/n253/mode/1up), using the edges independently of the inscriptions. H-380, the dark blade, fits no. 25 best by edge and width errors at all three contrast settings. At the middle setting, mean edge error is **0.52% of blade length** against 1.42% for the next best candidate. H-381 against 25 gives 1.36%. The [position of the box](landmarks.csv) near 53% of the length fits both. The [outline test](outlines.csv) favors the dark blade. It cannot settle which museum holds it. Count **one** secure three-sign inscription from the excavation.

### Does the mark identify bronze?

[Seven chemical analyses](https://archive.org/details/in.gov.ignca.18220/page/n406/mode/1up) include two at or above 2% tin. The 3.60% piece may be a [bar intended for chisels](https://archive.org/details/in.gov.ignca.18220/page/n114/mode/1up). The broken celt at 7.85% is assigned to [no. 9](https://archive.org/details/in.gov.ignca.18220/page/n116/mode/1up), distinct from the marked no. 16. The analysed lance head is 277e/2. **No printed sample number securely matches any of the three proposed marked implements.** One generic fragment has no subnumber. The [sample list](samples.csv) and [threshold checks](coverage.csv) cannot establish either that the mark implies bronze or that bronze requires the mark.

### How much actually carries over?

* No Harappa tool in this export carries the paired-wheel row from Mohenjo-daro. No [tablet](tablets.csv) carries 930, the dagger group or either of its consecutive pairs. The isolated 632 on H-809 is a weak link.
* A different axe, H-1520, has a tentative 645 003 900. [Mahadevan 5601](https://archive.org/details/TheIndusScript.TextConcordanceAndTablesIravathanMahadevan/The%20Indus%20Script.%20Text%2C%20Concordance%20and%20Tables%20-Iravathan%20Mahadevan/page/n156/mode/1up) has two lines with uncertain signs. The digital versions differ over what precedes this group. The full triple is absent from tablets. The first two codes, X and three strokes, led to H-941, H-2149 and H-2151. The [pair counts](pairs.csv) show why that short overlap alone is insufficient to identify a commodity.
* The last two codes, 003 900, occur on three Poor copper tablet readings at Mohenjo-daro. They run straight into 740 690 435 255, also on [H-12](https://ignca.gov.in/Asi_data/76884.pdf#page=205) among the six seals and on H-61 elsewhere. Searching **all** Harappa seals gives this [one combined sequence](bridges.csv). The three tablet records repeat one design. Compare [CISI II, pp. 204](https://archive.org/details/TheIndusScript.TextConcordanceAndTablesIravathanMahadevan/Corpus%20of%20Indus%20Seals%20and%20Inscriptions.%20Collections%20in%20Pakistan/page/n238/mode/1up), [205](https://archive.org/details/TheIndusScript.TextConcordanceAndTablesIravathanMahadevan/Corpus%20of%20Indus%20Seals%20and%20Inscriptions.%20Collections%20in%20Pakistan/page/n239/mode/1up) and [206](https://archive.org/details/TheIndusScript.TextConcordanceAndTablesIravathanMahadevan/Corpus%20of%20Indus%20Seals%20and%20Inscriptions.%20Collections%20in%20Pakistan/page/n240/mode/1up), especially the extra stroke in the fuller M-1475 reading. No such combination survives a Fair cutoff.

## The nearby seals give a different lead

![Two seals from one find share a single short stroke and a wheel at the end.](../../figures/hoard-seals.svg)

None of the [six seal inscriptions](seals.csv) shares even one of the six tool codes. The same is true across all 38 seals in this trench, even adding 368. However, [H-26](https://ignca.gov.in/Asi_data/76884.pdf#page=209) and [H-411](https://archive.org/details/TheIndusScript.TextConcordanceAndTablesIravathanMahadevan/Corpus%20of%20Indus%20Seals%20and%20Inscriptions.%20Collections%20in%20Pakistan/page/n302/mode/1up), two different one-horned animal seals, are the **only two Harappa seals in the export ending in 001 820** on their first recorded field. The [first register](https://ignca.gov.in/Asi_data/76884.pdf#page=406) gives 145 and the [second](https://archive.org/details/TheIndusScript.TextConcordanceAndTablesIravathanMahadevan/Corpus%20of%20Indus%20Seals%20and%20Inscriptions.%20Collections%20in%20Pakistan/page/n475/mode/1up) gives 117. Compare [4016](https://archive.org/details/TheIndusScript.TextConcordanceAndTablesIravathanMahadevan/The%20Indus%20Script.%20Text%2C%20Concordance%20and%20Tables%20-Iravathan%20Mahadevan/page/n108/mode/1up) and [4078](https://archive.org/details/TheIndusScript.TextConcordanceAndTablesIravathanMahadevan/The%20Indus%20Script.%20Text%2C%20Concordance%20and%20Tables%20-Iravathan%20Mahadevan/page/n110/mode/1up). Both lines also have 240, with an intervening sign on H-26. The shorter ending recurs on tablets H-1893 and H-2089 in different inscriptions.

How surprising is a repeat? I counted [all subsets](draws.csv) of the observed size and allowed **any ending occurring exactly twice** in each comparison pool. This gives 0.33% of six-seal groups from the site and 4.25% from Trench I. Allow any repeated pair, common or rare, and the fractions rise to 6.68% and 15.70%. Matching trench and stratum leaves just the observed six seals. These are descriptive comparisons after finding the pattern.

**A follow-up failed to reproduce it.** I predicted a repeated ending in the other six-seal group with a named trench, square and stratum. In N9/9, Trench III, Stratum VI, only two endings scored, 740 061 and 002 820. All six are graded Poor. [Vats, pp. 118](https://archive.org/details/in.gov.ignca.18220/page/n144/mode/1up) [and 119](https://archive.org/details/in.gov.ignca.18220/page/n145/mode/1up) reports broken objects and different depths. The group is a weak comparison. Across the [24 recorded groups](groups.csv) the only other repetition comes from two identical first-field texts.

**Working interpretation.** The arrow, fish and comb form a recurrent unit that can stay fixed while the opposite inscription changes, even to a single sign on H-940 and H-2148. That is consistent with a designation paired with a second field. A name, a good, an office and a ritual category remain possible. The right test for the seal ending is a second securely associated set with independently identified users or contents. For the fragments, the most useful evidence would be close views of H96-3048 and H95-2441 taken without showing the reader the restorations.

**Follow-up in [Study 116](../116-strokes/).** Plate XXII complicates the dating. A second weight search at Mohenjo-daro gives no clear association. A separate comparison identifies a five-sign tablet line on a seal with a longer inscription.
