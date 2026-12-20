# 147 · Do three strokes travel with the inscription?

[Drawings](lines.svg) · [Object register](objects.csv) · [Sources and editions](sources.csv) · [Test sequence](plan.md) · [Reproduce](../../methods.md#reproduce-study-147)

**On the Harappa tablet H-816 there are three long strokes on the other face. On the circular Mohenjo-daro pieces M-431 and M-432 the same three signs occur beside three long strokes.** Could someone at one city have put an amount on the back and someone at the other city have written it inline?

There is a stronger clue to the number of strokes. Look one place further along the line. When a group of long strokes comes just before sign 705, the group is almost always three. This works even after removing every line containing the three shared signs. A useful working reading is **a conventional pair within a longer formula**. A fixed quantity, a title containing a number and a graphic convention could all produce it. We have yet to identify what, if anything, was counted.

![H-816 has a plain vessel on the other face. The round pieces have a vertical stroke inside the vessel. Two seals share parts of the line. M-527 has a loop.](lines.svg)

These are schematic shapes in the order stored in the [digital edition](../../baseline.md). The numbers are catalogue codes. The drawing abbreviates M-965 and leaves the possible continuation of the circular text open. The word “vessel” describes a shape. It does not establish a commodity or a unit.

## What a numerical reading would have to explain

In a [Tamil discussion](https://library.cict.in/uploads/files/books/2.pdf#page=14), Iravatham Mahadevan sets out **சிந்துவெளி வரிவடிவங்களில் எண்கள்** (“Numbers in Indus signs”). An [Urdu history of writing](https://www.library.sindhila.org/book/62/read/1453) quotes an inventory that distinguishes signs and **اعداد** (“numerals”) in discussing Mohenjo-daro seals. The chapter's historical attribution of a language is a separate conjecture. I used the indexed Tamil text and chart description and the Urdu chapter excerpt. The direct Tamil PDF returned 404. Both are searchable in the graph with their English glosses and access notes.

The useful distinction here is between counting visible lines and establishing a number **in use**. Following [Parpola's comparison of substituting forms](https://www.sindhilanguagelibrary.com/assets/documents/pdf/647f088f1fff3.pdf#page=99), ask where one, two or four can replace three. Even a count would leave open whether it referred to goods, [work](https://www.harappa.com/sites/default/files/pdf/The-Indus-Script.pdf#page=12), a ritual grouping or another category.

* At **Harappa**, H-733 and H-734 repeat one design. With H-816 and H-857 there are three distinct paired designs containing `740 390 590`. Each has three long strokes and plain 700 on the other side. H-816 stores those two signs in the opposite order. Only H-816 survives a Fair-or-better filter. The 1977 edition appears to add an opening comb on 5276 (H-857). H-1291 and H-1800 have losses. H-1107 has no paired field in this export. Compare the [earlier reverse test](../135-reverse/).
* At **Lothal**, the second recorded field of L-198 continues the same opening with **two** long and **two** short strokes before a break. L-139 and L-196 preserve part of this sequence. L-198 bears multiple impressions in the [earlier stamp study](../146-context/closures.csv). Sharing the same piece of clay does not identify the stamp responsible for every sign. Another sealing, L-146, has `520 033 705`. [Rao's description of field 13191](https://ignca.gov.in/Asi_data/73044.pdf#page=73) reports two cord impressions. A literal count of cord impressions would miss this case.
* At **Mohenjo-daro**, M-965 and M-1739 are square seals with **two** long strokes after the opening. The [round tablets](https://ignca.gov.in/Asi_data/76884.pdf#page=143) carry three and the **internally marked** 705. The digital catalogue grades the round pieces Poor. Replacing 705 with 700 to make the parallel work would erase an observable difference.

## Two matches in the tablet comparison

Across [184 complete paired designs](pairs.csv) there are 258 distinct three-sign groups. Look for each on a tablet outside Harappa, immediately followed by a long stroke group. Only two [site and line matches](matches.csv) meet the rule.

| Group | Harappa opposite face | Elsewhere on the same line | Outcome |
|---|---|---|---|
| `740 390 590` | Three on all three designs | Three on M-431 and M-432, one design | Agreement depends on accepting the digital endings |
| `740 176 220` | Four on H-1825 | Two on copper M-511 and M-512, one design | Disagreement survives the quality restriction |

Across **all media**, 11 occurrences cover eight triples. Just one gives the same number as every paired Harappa design for that triple. None of the nine better-preserved occurrences does. [Short strokes were checked separately](summary.csv). This is too little evidence to generalize movement between faces.

## A more reliable prediction

Remove the opening `740 390 590` everywhere. Among [distinct complete lines](following.csv) with long strokes before 705, **56 of 59** use three. Restricting to Fair or better gives 45 of 47. Restricting instead to tablets gives 9 of 11. Two designs contain short `002` before 705. The long-stroke result does not apply to those.

I then masked the number in each eligible position. For each site I removed all its records from training, along with every line elsewhere sharing one of its masked frames. The baseline uses the most frequent long stroke count before any sign in that training set. The alternative uses only instances before the same following sign. Both were chosen after inspecting the data. [Each prediction](transfer.csv) is available.

| Following sign | Correct with that sign | Correct ignoring that sign |
|---|---:|---:|
| 705, central stroke | 57/60 | 0/60 |
| 706, central loop | 30/30 | 0/30 |
| 700, plain | 1/10 | 4/10 |
| 840 | 26/27 | 26/27 |
| All following signs | 196/427 | 175/427 |

The 60 are site-specific positions in 59 distinct lines across six sites. One line occurs in both Lothal and Mohenjo-daro. Holding out Mohenjo-daro alone leaves 17 training examples and recovers 42 of 42 there. Across all signs there were 142 ties or missing predictions in the conditional method, scored as misses. The improvement concentrates in a few contexts. This check predicts **which strokes** when their presence is known. It cannot predict their presence from the following sign alone.

**The three exceptions deserve different treatment.** H-846 has a catalogue single stroke before 705 and three beside plain 700 on the other face. Damage makes the first reading hard to confirm. At Chanhu-daro, [Mackay, p. 149](https://archive.org/details/in.gov.ignca.27263/page/n169/mode/1up) describes the yellow pair in square 8/F, locus 182. [Plate LII 34](https://archive.org/details/in.gov.ignca.27263/page/n417/mode/1up) shows a single stroke. The export's C-88 points to 35, but its own note identifies C-35 as the illustrated mate. No. 35 belongs with the different clay find C-87 from 9/D, locus 215. Count one photographic witness. Finally, the four-stroke reading comes from a pottery fragment H94-4898-352. The same numeric key 609 points to H94-4290-16 in the metadata file. We retained the field reading and suppressed this join. Excluding the disputed four leaves 56/58.

## How far does the round text run?

[The register](https://ignca.gov.in/Asi_data/76884.pdf#page=404) makes M-431 **E 1452**. Keep **E 1451** (field key 2416) separate. E 1450 (M-432) and E 1451 came from Trench E at ten feet. The [excavator](https://ignca.gov.in/Asi_data/47881.pdf#page=50) entertained a shared mould. We give their repeated sequence no extra weight.

The [1977 edition](https://archive.org/details/TheIndusScript.TextConcordanceAndTablesIravathanMahadevan/The%20Indus%20Script.%20Text%2C%20Concordance%20and%20Tables%20-Iravathan%20Mahadevan/page/n65/mode/1up) marks illegible material after the marked shape on 1609 and 1624. Hatching need not mean exactly one sign. The digital reading ends on 705 for M-432. On [3239, Mus. 11, M-430](https://archive.org/details/TheIndusScript.TextConcordanceAndTablesIravathanMahadevan/The%20Indus%20Script.%20Text%2C%20Concordance%20and%20Tables%20-Iravathan%20Mahadevan/page/n101/mode/1up), the edition gives a **doubtful fish**. On 3233 (M-433), both ends are insecure.

Of [56 lines outside the opening](endings.csv) with `033 705`, five end there. Of the 51 continuations, 35 start with a member of [Study 134's core fish set](../../../tools/nets.py). Only five begin with plain 220. Of 13 lines with exactly one sign left, only one ends with plain 220. A fish-like sign is a sensible detail to check under better light. We leave the end blank. These comparisons mix media and cannot supply a lost reading.

## Did two seals from one room combine into the round text?

[Room 43, House LXIV, Block 8, HR-B](https://ignca.gov.in/Asi_data/21765.pdf#page=114) yielded two white steatite seals and a miniature ivory bar, HR 5715. The building had undergone alterations. The report does not establish a workshop, ownership or the function of this room. HR 5713 is a different find.

* [M-965, HR 5656](https://archive.org/details/TheIndusScript.TextConcordanceAndTablesIravathanMahadevan/Corpus%20of%20Indus%20Seals%20and%20Inscriptions.%20Collections%20in%20Pakistan/page/n128/mode/1up) begins `740 390 590`.
* [M-956, HR 5699](https://archive.org/details/TheIndusScript.TextConcordanceAndTablesIravathanMahadevan/Corpus%20of%20Indus%20Seals%20and%20Inscriptions.%20Collections%20in%20Pakistan/page/n127/mode/1up) has `033 705` at positions three and four, followed by a fish with an internal mark. The narrative groups the finds at five to six feet. The [inventory, entries 222 and 251](https://ignca.gov.in/Asi_data/47881.pdf#page=57), gives five and two feet respectively.

The match suggested the test, so Room 43 cannot confirm it. From [373 eligible seals](rooms.csv), take the first three signs on one and two adjacent signs on the other. Compare the result with 20 entire five-sign tablet designs. [One of 122 same-room pairs](room_checks.csv) and 26 of 26,246 different-room pairs within the same area and section work. **All 27 give the very same design** in [the match list](assembled.csv). Requiring reported depths within one foot leaves 0/40 same-room pairs and 6/4,059 others. Removing Room 43 leaves 0/121 same-room matches. Requiring the pair to be final, or restricting both media to Fair or better, also removes the only same-room hit. No evidence here establishes that two seals were used together.

## A specific label for the copper series

[Marshall's volume II, p. 400](https://ignca.gov.in/Asi_data/47881.pdf#page=54) already relates repeated inscriptions to animal types. Can the loop in 706 carry the meaning “elephant” by itself?

All 11 tablet entries containing `033 706` are copper and carry the elephant code. They share **`740 923 033 706`**, with or without a short first stroke. There are two catalogue lines and just one shared ending. The notes explicitly reconstruct M-528, M-529 and M-530 from [M-527, DK 9169](https://ignca.gov.in/Asi_data/76884.pdf#page=168). A loop is visible on M-527. The shorter version occurs on [VS 2028, no. 11](https://archive.org/details/mohenjodaroandtheinduscivilizationvol3jmarshalled1931_292_u/page/n209/mode/1up).

There is a tempting near-match on **L 461**, from Chamber 27, Block 4, L area. No. 4 on that plate has text above a tiger, plus a second field. The 1977 edition gives two lines on 1704. Key 2488 ends the longer line with 705. M-2047 also has field number L 461 but a different, incomplete record. The drawing alone cannot settle the inner loop. Retain both records and one unresolved identification.

The [seal controls](motifs.csv) break the proposed one-to-one link. Among 28 seal records with `033 706`, 16 have the single-horned animal code and none the elephant code. [M-1155, DK 7538](https://archive.org/details/TheIndusScript.TextConcordanceAndTablesIravathanMahadevan/Corpus%20of%20Indus%20Seals%20and%20Inscriptions.%20Collections%20in%20Pakistan/page/n166/mode/1up) plainly shows an elephant below `740 760 335 002 033 705`. The substitutions also occur on seals H-53 and M-122 in the otherwise identical `520 033 _`.

**Use “elephant series” to locate the four-sign group on copper tablets.** The link to an image is real in this sample. Attributing the word “elephant” to any component would go beyond it. A whole inscription could name a group using an elephant emblem, a person, a rite or a class of object.

The next useful test is to hide the animal faces on independently photographed copper pieces, record the inner stroke and crescent without using reconstructed copies, then predict the reverse. Include other animals and unreadable cases. A second inscription family separating the crescent and the loop would let us test which part actually predicts the motif. A verified label would still require an independent use or a known referent to become a translation.
