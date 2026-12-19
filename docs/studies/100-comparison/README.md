# Study 100 · What does resemblance predict?

[Illustrated PDF](../../comparison.pdf) · [All matches](matches.csv) · [Seven tablets](substitutions.csv) · [Stroke check](counts.csv) · [Plan](plan.md) · [Project overview](../../../README.md)

**A single shape comparison gave us words we could look up, but no defensible Indus translation.** The last sign on two Harappa discs resembles a Linear B sign for *ka* in one comparison and a Sumerian sign read *še*, “barley,” in the other. If we accepted the second result, could we actually read the discs?

![The Indus disc line above the nearest Linear B and Sumerian glyphs. Under 798 the Linear B syllable is ka and the Sumerian word is barley.](../../figures/comparison.svg)

The upper row shows the catalogue order proposed in [Study 93](../093-discs/). The lower rows are the highest-scoring shapes. The Indus row is schematic. The calculation used the pinned [catalogue glyphs](sources.csv) and standardized Noto renderings. Read the columns vertically to see the individual comparisons.

## What direct substitution produces

| Field on H-1922 and H-248 | Linear B and Aegean reference | Sumerian reference |
|---|---|---|
| Both discs · 400 740 920 320 233 240 798 | B019 · *ja* · *ku* · *nu* · sword · B018 · *ka* | *munus* (woman) · *za* (?) · 1 · *za* (?) · 2 · 2 · *še* (barley) |
| H-1922 · 700 032 | vessel · 1 | 5 · 1 |
| H-248 · 700 033 | vessel · B236 | 5 · 4 |

These are individual readings or labels in the **reference systems**. A Linear B syllable supplies a sound. A logogram can identify a kind of object. B019, B018 and B236 have no more specific value in this lookup. The Ur III annotations give [*munus* as “woman”](https://github.com/cdli-gh/mtaac_cdli_ur3_corpus/blob/8de9ca283f7bf9308928c4dd707b3a9b720e7491/ur3_corpus_data/annotated/morph/P100/P100151.conll), [*še* as “barley”](https://github.com/cdli-gh/mtaac_cdli_ur3_corpus/blob/8de9ca283f7bf9308928c4dd707b3a9b720e7491/ur3_corpus_data/annotated/morph/P100/P100001.conll) and [an unspecified sense of *za*](https://github.com/cdli-gh/mtaac_cdli_ur3_corpus/blob/8de9ca283f7bf9308928c4dd707b3a9b720e7491/ur3_corpus_data/annotated/morph/P103/P103293.conll). Other uses of these signs are possible. Adjacent numbers are left separate. No rule for combining them has been established here.

The idea of a barley ration is attractive. Three observations work against adopting it.

- **The choice is fragile.** The score for 798 is 0.584 for *še* and 0.557 for *udu* (“sheep”). The Linear B alternatives are *ka* at 0.652 and “wheel” at 0.649. These scores measure overlap of rendered shapes. They have no probability interpretation.
- **The proposed reading loses distinctions.** The two different fish-like signs 233 and 240 both become “2” in the Sumerian comparison. On the [Mound F tablets](../099-size/), a change between possible variants 176 and 178 switches “bran” to “place.” Keeping the most attractive noun would introduce a choice after seeing the result.
- **The objects supply no independent barley label.** [H-1922 came from fill or surface debris](../093-discs/#what-the-excavation-records-let-us-say). We have no sealed, independently identified grain lot belonging to either disc. A grain reading would need to predict contents on other objects and distinguish grain from livestock or an issuer's mark.

The [full substitution table](substitutions.csv) also includes H-962, H-313, H-959, H-311 and H-319. For example, H-319's `520 220 415` becomes *za* · B018 · *qa* or 1 · 2 · 1. The Linear B *za* here and cuneiform *za* above come from separate traditions and correspond to different Indus codes.

## Can it recover a visible count?

Before ranking, we chose the repeated tall strokes as a simple check. If the closest shape conveys their visible count, three strokes should return three. This tests the matching method under that assumption. Whether the marks encode amounts, categories or something else is a separate question.

| Indus code | 031 | 032 | 033 | 034 | 035 | 036 | 037 | 039 | Exact |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Visible marks | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 9 | |
| Linear B with Aegean numbers | — | 1 | — | 800 | — | — | — | 90,000 | **0/8** |
| Sumerian sample | **1** | 1 | 4 | **4** | — | — | — | — | **2/8** |

A dash means the nearest match was outside the numeral list. Code 038 is absent from the clean sample. Of 40,320 permutations of the eight target counts, 2,880 (1 in 14) score at least two with the Sumerian guesses fixed. The Linear B result never exceeds the shuffled scores. The shapes are related, the sample is small and the reference inventories differ. This is a descriptive check on one matching procedure. It cannot establish a language relationship or rule out historical contact.

## Scope and sources

- Linear B records Mycenaean Greek, including palace transactions centuries later than the urban Indus period. See [Nakassis, *Linear B*](https://doi.org/10.1093/acrefore/9780199381135.013.8680). We used 211 encoded characters from the [syllabary](https://www.unicode.org/charts/PDF/U10000.pdf) and [ideogram block](https://www.unicode.org/charts/PDF/U10080.pdf), plus 45 [Aegean numbers](https://www.unicode.org/charts/PDF/U10100.pdf). Unicode names give a reproducible, limited lookup.
- Sumerian is a language written in cuneiform. We used 59 glyphs with 60 selected [gloss records](readings.csv) linked through the [Oracc Sign List](https://github.com/oracc/osl/blob/9b5f358c29636a3c23c505e19a2f58dd2e9687ef/00lib/osl.asl) and [CDLI's Ur III annotations](https://github.com/cdli-gh/mtaac_cdli_ur3_corpus/tree/8de9ca283f7bf9308928c4dd707b3a9b720e7491), plus 18 unit forms for 1–9 in the diš and aš series. This small, economically biased inventory uses modern standardized glyphs. It does not reconstruct early pictographs or the handwriting of Ur III scribes.
- The [plan](plan.md) specifies the selected objects. This is a retrospective comparison on familiar objects. All 637 codes were ranked against each reference set with the same procedure. Every code gets a nearest neighbour even if the resemblance is poor. No pronunciation or gloss entered the shape score. We kept the second match and score difference for inspection.

[Reproduction steps](../../methods.md#reproduce-study-100) · [Pinned inputs](sources.csv) · [Return to the Harappa photographs](../099-size/photographs.md)
