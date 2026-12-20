# Study 149 · Can tablet shape predict the other face?

[Question and prior knowledge](plan.md) · [Excavation audit](excavation.csv) · [Sources by page](sources.csv) · [Reproduce the tests](../../methods.md#reproduce-study-149)

**Imagine turning over a copper tablet from Mohenjo-daro.** It carries the same seven signs as a dozen tablets with a hare on the other side. If it measures 31 by 16 mm, the better guess is a single elaborate sign. On a broader piece, expect the hare. The narrow example is [M-593, p. 150](https://ignca.gov.in/Asi_data/76884.pdf#page=186). Whether its sign `753` actually *means* hare is a different question. In the field export we have only two occurrences of that sign, both on worn strips with the same long text.

We can now anticipate the **kind of mark** on the other face across several designs. We still lack an example in which an isolated sign successfully predicts the same animal on a different matched inscription. That distinction matters when using pictures to infer words.

![Scale diagrams for the three seven-sign pairings and the short rhinoceros line](format.svg)

## What earlier researchers saw

* [Mackay, 1938, p. 368](https://archive.org/details/in.gov.ignca.18225/page/n390/mode/1up) distinguished strips, squares and rectangles and suggested engravers kept blanks ready. He had already observed that long strips carried inscriptions. [On p. 364](https://archive.org/details/in.gov.ignca.18225/page/n386/mode/1up) he explicitly compared a single complex sign on one piece with an animal on another.
* [B. M. Pande, *Puratattva* 21, pp. 25–28](https://ignca.gov.in/Asi_data/79280.pdf#page=36) considered the overlapping archer and goat associations. He proposed family or guild insignia and possible additions after transfers of ownership. These are conjectures about social use.
* Ute Franke-Vogt stressed a **“normativen Relation zwischen Bild und Schrift”** (a regular relationship between image and writing) with exceptions in both directions. We checked the German quotation in [Parpola 2008, p. 138, note 13](https://media.githubusercontent.com/media/chinmaymk/indus-script/main/data/raw/parpola_2008_copper_tablets.pdf#page=7). Her 1990 dissertation, pp. 312–313, was unavailable for direct inspection. Note 12 gives Hunter’s contrary view of independence.
* [Parpola, 2008, figs. 1a–b and pp. 135–136](https://media.githubusercontent.com/media/chinmaymk/indus-script/main/data/raw/parpola_2008_copper_tablets.pdf#page=3) proposed “pictorial bilinguals,” possibly representing divinities, and explicitly discussed the shared sign for two pictures. His drawings synthesize types from multiple copies. The same copy can inform a reconstruction and its later digital transcription.

We tested what those observations allow us to predict. Our contribution here is a comparison across withheld texts, an audit of the apparent exception and an explicit check of whether a meaning carries across texts. The format distinction and the correspondences themselves have a long history.

## Which texts appear with both pictures and isolated signs?

We took every complete single-line field of at least three codes on these copper tablets. Of 160 fields on 154 records, 116 have a catalogue motif, 20 have a separate one-sign field and 24 lack either classification. Five exact texts occur with both kinds of reverse. The codes below belong to the pinned export. An entry such as `Othr` records an unspecified design.

| Main line | Motifs in this export | Records with motif | Single sign codes | Records with sign |
|---|---|---:|---|---:|
| `407 321 407 845 033 705 235` | Hare | 12 | 753 | 2 |
| `740 900 850 407 061 845 806` | Human figure, horned archer in the drawings | 10 | 777, 780, 781, 782 | 4 |
| `407 032 520 095 585 017 231` | Goat, buffalo, other | 3 | 777 | 4 |
| `740 615 503` | Rhinoceros | 1 | 341 | 2 |
| `740 384 233 806` | Other | 1 | 749 | 2 |

[All fields](faces.csv) · [Copies and alternative samples](bridges.csv) · [Transfer between texts](transfer.csv)

**Only `777` crosses two rows.** The archer and mixed animal groups have no shared motif code. When we exclude repeated excavation identifiers, incomplete physical pieces and explicit reconstructions, even that comparison disappears. The second row loses M-604. The mixed group retains only the unmeasured buffalo as a picture. `Othr` is too coarse to identify a species. Excluding it still yields no positive match.

Mackay gives us a useful alternative. His plate XCIII nos. 1 and 11, DK 3697 and DK 4672, have the same inscription in his account. Mahadevan's 2901 and 2911 also pair them. The digital readings end in `220` and `231` respectively. If we group just this pair, **`782` also crosses the archer and mixed groups**, again without a common picture. The four sign codes may encode varieties of a single device. Neither splitting nor grouping them establishes a word for a particular animal. A broader emblem or a class of figures remains possible.

We searched all media for the seven reverse codes, including damaged records. Outside copper we found `777` at the end of the line on Harappa seal H-598, which has a separate `822` field, and `780` on broken M-167. Both have a unicorn motif code. A sign inside a line can have a different function from an isolated one. M-596 has `749` opposite a broken field, and M-1566 has only `782` in the export. M-593 and M-1547 are both graded poor. We cannot independently recover every detail of `753` from their photographs. The additional hare DK 5976 came from Block 1A, Room 58. Corrosion had already made its text unreadable to Mackay.

## The prediction test

For each seven-sign row, set every copy aside. Learn a dividing ratio of long edge to short edge from the other two rows. Predict a single sign for strips above the boundary. A simpler comparison always guesses the commoner reverse among the training records, here a picture. One mixed-group picture has no usable dimensions.

| Text withheld | Learned boundary | Shape correct | Commoner reverse correct |
|---|---:|---:|---:|
| Hare | 1.817 | 14/14 | 12/14 |
| Archer | 1.748 | 13/14 | 10/14 |
| Mixed | 1.751 | 6/6 | 2/6 |
| All three | | **31/32** | **22/32** |

The fixed boundaries 1.60, 1.75 and 1.90 each make the same single error. By collection the learned rule gets 17/18 in CISI I, 12/12 in II and 2/2 outside these volumes. After removing incomplete pieces, explicit reconstructions and repeated field numbers, it gets 22/22, or 17/17 if a field number is also required. The strict mixed group then contributes only strips. This is a retrospective test on three designs, with many copies and possible duplicate records. It cannot provide a probability for a new excavation.

**How far does the rule travel?** In an exploratory check at 1.75, seven additional texts of that length give 10/10, six pictures and four signs. Two are close variants of the mixed line. At all other lengths combined it gives **79/86**, slightly worse than always guessing a picture (80/86). The compact M-516 and M-517 have `341` despite being almost square. M-517 was reconstructed from M-516. Some multi-field tablets contribute two rows in this check.

[Predictions](predictions.csv) · [Scores](scores.csv) · [Other texts and lengths](outside.csv)

## The exception leads to a room

The pinned [inventory](../148-register/inventory.csv) links M-604 to DK 4807 and text 2914. The dimensions are 34.3 × 26.2 mm, a ratio of 1.31. Three separate checks change how we interpret this entry.

1. [M-604 A, B and B bis](https://ignca.gov.in/Asi_data/76884.pdf#page=188) all show a strip. The outline of A is about 199 by 88 pixels on a 617-pixel-wide page. No absolute scale is needed to see the discrepancy.
2. The [CISI I register, p. 370](https://ignca.gov.in/Asi_data/76884.pdf#page=406) gives M-604 as DK 3447, ASI 63.10.241. [Mahadevan, Appendix V, p. 820](https://archive.org/details/TheIndusScript.TextConcordanceAndTablesIravathanMahadevan/The%20Indus%20Script.%20Text%2C%20Concordance%20and%20Tables%20-Iravathan%20Mahadevan/page/n828/mode/1up) gives this accession to 3315, DK 3447(2). The digital link to 3315 sits on M-602. Its printed accession, in turn, points to 3414, digitally associated with M-1563. We retained all three conflicts.
3. [Mackay, p. 366, no. 9](https://archive.org/details/in.gov.ignca.18225/page/n388/mode/1up) describes a smaller 1.3 × 0.6 inch strip adhering to a larger animal tablet in **Block 9, House VII, Room 18**, level −2.8 ft. No. 14, DK 4807, is a horned archer in **Block 10, House I, Room 13**, level −8.5 ft. Its 1.35 × 1.03 inches convert to 34.29 × 26.16 mm, matching the digital dimensions of M-604 after rounding. The printed register assigns DK 4807 to M-584. M-2050 also carries that number in the digital data.

The smaller DK 3447 is the stronger candidate for M-604. Substituting its format **only as a sensitivity check** gives 32/32. The primary score remains 31/32. The crosswalk does not certify `777` on M-604. Physical adhesion tells us how two pieces were recovered. Their owners, the function of the room and whether the pieces circulated together remain unknown.

The possible goat DK 4672 came from the same excavator-defined house as DK 3447, in **Room 51**, level −4 ft. Its strip counterpart DK 3697 came from **Court 15, House IV, Block 2**. A shared inscription can span buildings. We have no secure deposit or diet sample linking these pieces to a household activity.

## Does the crescent mean elephant?

[All 45 fields containing `923` and the reverse-code search](occurrences.csv) extend the [previous register audit](../148-register/). Eleven copper records have an elephant with `740 923 033 706`, four with an initial `001`. Three of those four explicitly copy M-527 in reconstruction. This is one closely related series. M-531 preserves `000 923 000` and no secure motif in the export. M-532, reviewed in Study 148, has no transcribed field to count.

The composite creature on L 461 accompanies `001 740 923 033 705` and another field. The final code differs. Parpola already connected B12 and B6, so that tiny distinction merits independent checks on the metal. On seal M-1715 a unicorn accompanies a longer line containing `740 923 033 705`. On M-677 intervening signs separate `740 923` from `033 706`. Of 28 seal fields with `923`, 21 have explicit motif codes. Only the broken M-1153 has an elephant, against 18 unicorns, a zebu and a tiger. The visible sequence continues `877 032 803`. The crescent alone is a poor guide to species. A correspondence of an entire formula with a design remains useful.

## Could another line mark a new owner?

[Both slash-separated inscriptions](additions.csv) have their full pair of lines elsewhere as two catalogue fields, M-573 with M-574 and M-577 with M-1532. In each pair one line also occurs alone, on three and five records respectively. Recurrence of both lines weakens a unique personal afterthought as a general explanation. Field divisions cannot date the engraving or identify the side. A repeated transfer between the same groups could produce the same observation.

Mackay thought an upper line on DK 3696 (M-1457) was added later. Its `407 845 220 415` also occurs on M-1456 and the reconstructed M-507 and M-508. The next discriminating evidence would be raking-light images of groove intersections, stroke depth and corrosion on these lines. A later cut should cross or disrupt an earlier finish. Until that test, neither a change of owner nor a religious function can be read off the tablet.

The most useful new inscription for a translation would be an independently legible `753` on a different full line, paired elsewhere with a picture. Record the expected hare **before** inspecting its counterpart. A different clear animal would count against a unique hare reading. A second hare would justify looking for a further independent series and testing broader possibilities such as a group emblem.
