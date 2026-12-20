# Study 150 · Contexts at 332 archaeological sites

[Download the two partitions](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/site-cohort.zip) · [Site register](sites.csv) · [Design and frozen assignment](plan.md) · [Regional coverage](coverage.csv) · [Sources](sources.csv) · [Reproduction](../../methods.md#reproduce-study-150)

**232 sites are available for developing hypotheses. A further 100 are reserved for future tests.** Each row counts a physical locality once. A dated sample, a building, a tablet and a modern publication can all refer to that locality. Each has its own evidential limits.

| Sampling area | Development | Holdout | Total | Development sites with an Indus field or CDLI catalogue link |
|---|---:|---:|---:|---:|
| Indus sphere | 40 | 16 | 56 | 27 |
| Anatolia | 45 | 21 | 66 | 2 |
| Egypt | 28 | 12 | 40 | 1 |
| Syria | 25 | 12 | 37 | 11 |
| Iraq | 17 | 8 | 25 | 8 |
| Iran | 20 | 11 | 31 | 6 |
| Israel | 57 | 20 | 77 | 6 |
| **Total** | **232** | **100** | **332** | **61** |

**The 61 are starting points for tracing texts.** The [Indus comparison](inscriptions.csv) links 27 places to 4,326 catalogue records, including 1,398 tablet records. We keep a possible Tigrana match separate. The [34 CDLI links](cuneiform.csv) identify catalogue proveniences. Their totals can include different periods, objects and levels of certainty. Neither catalogue identifies everything excavated at a site. A missing link says nothing about whether people there wrote. Egypt in particular needs sources beyond CDLI.

## What is actually in the graph?

* **[3,142 radiocarbon measurements](dates.csv)** at 236 sites from Palmisano, Bevan, Lawrence and Shennan’s NERD v6.0. Of these, 2,319 have a context string, ranging from a general level to a specific lot. 180 sites have at least one measurement meeting our 3300–1300 BCE overlap rule. Another 56 qualify only for the broader 3800–550 BCE comparison. The sampled material and its estimated age stay together. A charcoal date cannot automatically date an inscription.
* **[93 plant records](plants.csv)** at 56 sites in Jennifer Bates’s Indus dataset. Each row retains the phase, reporting of flotation, marked columns, impressions and bibliography. The rows include mixed phases and impressions on objects. Presence in sediment or clay alone cannot identify food eaten by a resident.
* **[40 Egyptian localities](egypt.csv)** with manually summarized period and setting evidence from UCL’s *Digital Egypt for Universities*. Examples include a fort and temple at Elephantine, cemeteries, settlements and mining. The selection is heavy on burial contexts. The sector groups are editorial. They do not define ancient territories.
* **[Eight western Anatolian comparisons](atlas.csv)** with Zangger and Aşınmaz’s LuwianSiteAtlas. The links retain local names, district, province, periods and references. An atlas category applies at site level.
* **[Regional readings](notes.csv)** with original expressions, English search glosses and explicit limits. Search `مخازن`, `مقیاس حسابداری`, `arşiv ve kütüphane`, `חדר מכתבי לכיש` or `ex-four`. Specific communities are named only where there is supporting evidence. The modern sampling area cannot identify an ancient population, ruler or language.

In [the offline graph](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/graph/explore.zip), choose **332 sites**, filter by region or name and follow an annotation. Expand individual source records for context, sample material and references. Search `P-2060` to reach the charcoal samples below. The default search and navigation exclude the 100 reserved site cases, their place nodes and their observations. The checkbox reveals them. This is a guard against accidental use. The underlying data are public.

## Does a grain bin yield a grain sample?

A development-only check scanned 2,146 dated samples. We looked for storage words in the context description. Separately we looked for grain or cereal names in the material and species columns. This prevents a phrase like “grain bin” from supplying its own answer.

| Evidence | Sites |
|---|---:|
| Explicit storage language | 6 |
| Also a grain sample somewhere at that site | 3 |
| Grain and storage on the same sample record | 2 |

At **Megiddo**, sample RTK-6741 came from a grain bin in a house destroyed by fire. The dated object was an **olive stone**. Nine other entries from the site identify grain. At **Boğazköy**, eight grain entries mention the Büyükkaya silo complex. The Hittite archive discussed in Okan Koç’s [Turkish study](https://dergipark.org.tr/tr/download/article-file/1201113#page=8) is at Büyükkale. These names refer to different parts of the city. At **Telul eth-Thalathat II** the granary sample itself is listed as Cerealia.

[Inspect all six sites and sample IDs](storage.csv). The search is exploratory and sensitive to language, publication practice and what excavators chose to date. The eight entries from one complex are not eight independent sites. An olive stone does not establish what the bin usually held.

## A more specific link to a readable tablet

At **Malyan**, the [original date publication, p. 225](https://www.cambridge.org/core/services/aop-cambridge-core/content/view/05E867B604D27DA213A65547829D9AC6/S0033822200004070a.pdf/div-class-title-university-of-pennsylvania-radiocarbon-dates-xx-div.pdf#page=16) places charcoal P-2060 and P-2061 in EE 41, lots 29 and 17. It calls the tablets in the building neo-Elamite. The [Penn Museum’s 73-8-12](https://collections.penn.museum/collections/object.php?irn=568392) is an Elamite administrative account of **gold**, with a seal, from EE 41 **lot 33**. The museum classifies it as Middle Elamite. [Encyclopaedia Iranica](https://www.iranicaonline.org/articles/malian/) also discusses metal transactions in the Middle Elamite building.

We have a shared excavation designation and a mismatch at lot level. The date list need not describe this particular tablet. Both period labels survive in the graph, and neither charcoal date was transferred to it.

At **Abydos**, the [Egyptian ministry’s Arabic report](https://egymonuments.gov.eg/ar/news/new-discovery-of-foundation-deposits-and-the-storerooms-of-ramesses-ii-s-temple-in-abydos/) distinguishes inscribed foundation plaques from later Ptolemaic cattle remains deposited in storeroom niches. Both are also separate from the much earlier tomb tags. At **Ugarit**, the [French discussion of the former kiln](https://www.persee.fr/doc/mom_1762-0503_2008_rpm_17_1_3736) explains why a familiar room label can prejudge the use of tablets. We retained the disputed label as a search term.

## Consequences for an Indus reading

The strongest comparisons would join a text to a specific package, sealing or transaction. At Kalibangan one plant record describes reed and twine on seals and barley on terracotta cakes. It cites a Swat appendix, so that source needs verification. At Lothal an Oryza husk impression on a clay lump cannot be assigned to one of the warehouse sealings without an object number. Neither association warrants a word for a cereal.

The next test should distinguish a sign naming contents from one identifying an authority. The former should track independently identified contents across handlers. The latter should follow a repeated stamp across changes in contents. Both require secure object associations. No holdout outcome was scored and no sign is translated here.

## What the reserve can test

The 100 reserved sites comprise **75 geographic blocks**. The 12 Egyptian sites represent only two blocks. A regional comparison must report that dependence. The design deliberately sends previously linked sites to development, so it cannot estimate the prevalence of writing. Site names and some source descriptions were visible while establishing eligibility. Reserve the sites for newly coded outcomes with rules fixed in advance. See the [evaluation protocol](plan.md).

The downloadable ZIP separates the four site-indexed tables into development and holdout folders. All five enrichment and analysis files are development only. The [GitHub directory](https://github.com/BRBCoffeeDebuff/indusLongRunningWorkflow/tree/main/docs/studies/150-sites) contains the combined tables with the frozen site register, documentation and source checksums.

NERD v6.0 and LuwianSiteAtlas are adapted under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Bates’s release is CC0. See [sources](sources.csv) and [input file hashes](input.csv) for attribution and versions. The transformations include filtering, coordinate coarsening, alias resolution, calibration screening and site assignment. The new interpretations are ours.
