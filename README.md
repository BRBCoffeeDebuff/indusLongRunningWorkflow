# Reading the Indus inscriptions

**Can we recover the meaning of signs on actual Indus tablets, seals, impressions and pottery?** This project works toward translations that make a correct, specific prediction about another object. It focuses on the short inscriptions of the Harappan civilization in South Asia, especially the urban period around 2600–1900 BCE. The underlying language, the extent to which the signs record speech and the meanings of individual signs remain open questions.

[Knowledge graph](graph/) · [Research baseline](docs/baseline.md) · [Earlier work](docs/history.md) · [Findings](docs/progress.md) · [Methods and code](docs/methods.md) · [Download the repository](https://github.com/BRBCoffeeDebuff/indusLongRunningWorkflow/archive/refs/heads/main.zip)

**[Search the cited evidence](graph/search/)** by object ID, keyword or multilingual question. The [pilot](graph/search/ranks.csv) follows premises and conflicting reports from a verified Neon export. The current search covers 479 cited observations and interpretations across the 232 development sites. The original comparison used 393.

## What can we read today?

**We can identify some recurring groups, constrain their order and sometimes predict a damaged sign. No Indus word or sound value has been securely established here.** Consider two small faience discs from Harappa.

![Two Harappa discs share the same seven signs. H-1922 has two upright marks on the other face and H-248 has three.](docs/figures/discs.svg)

[The excavators had already compared the discs](https://www.harappa.com/sites/default/files/pdf/Kenoyer1997_Excavations%20at%20Harappa%201994-1995%20New%20Perspective.pdf#page=31). Our [order test](docs/studies/093-discs/) found that only one of 14 ways around the circle keeps both overlapping fragments continuous in catalogue order. The other faces differ by a stroke. **“Same designation, two” and “same designation, three”** are useful working descriptions. A grade, a quantity and a series number would all fit. We still need evidence of what varies with those marks.

Three-digit numbers in the drawings identify shapes in the digital catalogue. A recurring shape can have several uses. A group of shapes can contain more than one word.

## What might the signs convey?

| Hypothesis | Evidence that would help distinguish it |
|---|---|
| Written speech, including names, titles or phonetic spellings | A proposed reading predicts new spellings or grammatical alternations across sites, with independent support for its sound values. |
| Identity, origin, ownership or authority | A group follows an independently identified issuer or workshop across goods, materials and destinations. |
| Goods, quantities, units, work or entitlements | Marks predict measured contents, weights, or a recoverable calculation on objects set aside from the analysis. |
| Ritual or social categories | A group follows a repeated, securely identified practice after matching object type, period and location. |
| A mixed system, possibly readable across languages | Different parts behave differently. For example, a stable emblem might combine with a changing numerical field and a locally variable name. |

## How the evidence fits together

1. **Start with the find.** Link catalogue entries to photographs, drawings and excavation registers. Track site, date, stratigraphy, building, nearby objects, material and technique. Separate the place of recovery from the place of use. A warehouse, affluent household, royal estate or ruling group needs independent archaeological support. One disc came from fill or surface debris.
2. **Compare like with like.** Keep each face attached to its object. Search for repeated groups, substitutions, mirror images and the same design on different media. Count copies separately from independent designs. Inspect the [linked design comparisons](docs/studies/096-two-parts/) or [object and source links](docs/studies/099-size/links.csv).
3. **Make a prediction that could fail.** Hide a sign, hold out a site or remove exact copies. Check whether a simple frequency guess works just as well. Keep wrong predictions and disputed source readings visible.
4. **Test meaning independently.** Readable administrative records can show what evidence for a unit or ration would look like. A resemblance to a foreign sign is a lead. To adopt a translation we want a specific referent or sound, an independent check, success on new evidence and an advantage over plausible alternatives.

### Research context

[Rao and colleagues](https://pubmed.ncbi.nlm.nih.gov/19666571/) studied how sequences constrain a missing sign. Their [entropy analysis](https://pubmed.ncbi.nlm.nih.gov/19389998/) and [Sproat’s comparison with nonlinguistic systems](https://doi.org/10.1353/lan.2014.0031) illustrate the debate over what those constraints imply about speech. [Mukhopadhyay](https://www.nature.com/articles/s41599-019-0274-1) develops a semantic interpretation from structure and context. Our studies separate tests of order, function and meaning so a success on one question can be evaluated on its own.

## Where to start and why the numbering begins at 93

The numbers follow the original research sequence. Studies 1–92 developed the corpus, competing hypotheses and controls. [The historical index](docs/history.md) and [review](docs/progress.md) summarize that work. **Study 93 is the first full report published here.** It can be reproduced independently of the earlier notebooks and cumulative database.

The [baseline guide](docs/baseline.md) starts with one public transcription, 4,694 catalogue keys, 5,679 recorded fields and 2,157 distinct complete designs. It explains which records were excluded, how to check the four central objects and how to regenerate all eight calculated tables, including two from a separate Sumerian corpus.

| Study | Main result or constraint |
|---|---|
| [93 · Seven signs around a disc](docs/studies/093-discs/) | The predicted round fragment was rectangular. Its straight inscription helped locate a break in the circle. |
| [94 · Do two signs form a unit?](docs/studies/094-sign-pair/) | The pair 920 320 has stronger support than an invariant three-sign group. |
| [95 · What changes on the other face?](docs/studies/095-boundaries/) | Physical faces help separate repeating groups from changing marks. |
| [96 · Where do four signs divide?](docs/studies/096-two-parts/) | A graph of 378 designs tests competing divisions using groups that exchange partners. |
| [97 · Four photographed seals](docs/studies/097-exchanges/) | Only five of 24 sets discriminate the middle division from both alternatives. |
| [98 · A chipped tablet at Harappa](docs/studies/098-harappa/) | Of 47 correct restorations in a test, 43 had an exact earlier copy. The two-stroke proposal for H-2098 remains unverified. |
| [99 · Four tablets from one square](docs/studies/099-size/) | A probable duplicate carries two sign codes. A simple relationship between mark count and object size breaks down. [Photo references](docs/studies/099-size/photographs.md) narrow the search for the other views. |
| [100 · What does resemblance predict?](docs/studies/100-comparison/) | A single comparison of 637 signs with Linear B and Sumerian references recovered zero and two of eight stroke counts respectively. No translation passed this check. |
| [101 · One inscription, three different companions](docs/studies/101-cross/) | A four-sign field accompanies two different stroke counts and a cross beside a roofed figure. Two editions of H-304 give different matches. |
| [102 · What can the overlapping loops predict?](docs/studies/102-bangles/) | Two recurring arrangements suggest how to read an unclear sign on two tablets. A separate size test links field records to 19 marked bangles. |
| [103 · The rhinoceros and the rods](docs/studies/103-rods/) | A bracketed group accompanies a rhinoceros on five tablets. Its use in longer lines and a disputed sixth example limit the reading. |
| [104 · The fork and the wedge](docs/studies/104-horn/) | A Dholavira photograph resolves a disputed stroke count. Three and four strokes alternate in five settings, including one shared by Harappa and Lothal. |
| [105 · Two tablets, two mounds](docs/studies/105-provenance/) | The photographed field number and the trench description favor Mound D for H-174. Three and six strokes on proposed parallels remain uncertain. |
| [106 · What do the tall strokes measure?](docs/studies/106-impressions/) | One tall stroke changes to two on seals from two cities. Three weighed discs share a stamp and fit one of four regional weight ranges. |
| [107 · What fits in a Harappan jar?](docs/studies/107-vessels/) | Three large vessels suggest a local scale. A small pot rules out using either proposed large measure for all such marks. |
| [108 · Two pairs of seals](docs/studies/108-five/) | Two pairs share locally rare signs at closely matched findspots in Mohenjo-daro. The same test found no matches in 11 pairs elsewhere in the city. |
| [109 · Six cells or eight?](docs/studies/109-grids/) | H-1951 differs from seal H-49 in the number of grid cells as well as the oval. The oval failed to predict the reverse scene on two other designs. |
| [110 · The two grids and the room at Harappa](docs/studies/110-panels/) | Paired grids agree on 14 of 15 seals. A copper tablet breaks the pattern. Two fish prisms and a disc from one room share a two-stroke field. |
| [111 · One inscription, three counts](docs/studies/111-layers/) | Repeated signs accompany two, three and four strokes in two local pairs. A comparison of both faces links an excavation illustration to a different candidate tablet. |
| [112 · Where does the inscription end?](docs/studies/112-stand/) | Two Bhirrana seals share a fork and six strokes in different layouts. Adding a separate mark to nine seal texts gives one whole match on another seal and none on tablets. |
| [113 · What could the three strokes count?](docs/studies/113-pieces/) | A three-sign group links tablets to seals with different animals. A possible gaming piece has the same three strokes and four original projections. |
| [114 · Three tools and two wheels](docs/studies/114-metal/) | A short group connects two tablets and a seal. Measured tools and seals test proposals about bronze, weight and royal titles. |
| [115 · Two broken tablets and the Harappa hoard](docs/studies/115-hoard/) | Two parallel inscriptions predict missing signs on H-2150 and H-2151. Excavation records separate a jar of tools from a group of six seals. |
| [116 · Where does the tablet line end on a seal?](docs/studies/116-strokes/) | A complete five-sign line on copper tablet M-605 recurs on seal H-134 before two high strokes and a diamond. |
| [117 · What was on the broken copper tablet?](docs/studies/117-companions/) | The first three signs on M-594 predict 255. A comparison at Harappa tests what they predict on the other face. |
| [118 · What changes when a comb appears?](docs/studies/118-comb/) | A likely chevron on H-802, an unresolved break on H-893 and a test of three proposed signs for a tenant’s share. |
| [119 · Three marks, three measures?](docs/studies/119-goblets/) | Two stamped goblets, a test on 1,186 seal inscriptions and a proposed reading of three rounded signs on tablets. |
| [120 · A probable reading for M-540](docs/studies/120-columns/) | Two signs and a patterned panel on a worn tablet. The carrier figure and the findspots of three copies test two possible meanings. |
| [121 · Two faces of M-471](docs/studies/121-two-faces/) | A seal combines signs from both faces of a tablet. Where the marked fish can stand, and why a disputed sign on an ivory cube matters. |
| [122 · The view from Harappa](docs/studies/122-landscape/) | Compare the goblet stamps with trees, river channels, mountain slopes and a pipal leaf on a Kalibangan seal. |
| [123 · Three peaks and a tree](docs/studies/123-tree/) | Why a tree on another face is easier to predict than a place name, and what the two inscriptions on a prism have in common. |
| [124 · A square at the break](docs/studies/124-band/) | Test a restoration on H-1800, check the published comparisons and map two older tablets near the stamped goblets. |
| [125 · The axe and the peaks](docs/studies/125-axe/) | Check a proposed mountain name against seven seals, a copper axe and the places where they were found. |
| [126 · Two goblets and four seals](docs/studies/126-enclosure/) | Compare two designs found together at Harappa with a pair of seals from one enclosure at Mohenjo-daro. Check the well and the tablet in the next court. |
| [127 · Four strokes beside a tree](docs/studies/127-leaf/) | Test “four pots” against seal inscriptions, two faces of a Harappa tablet and an ivory rod. Can a leaf-shaped sign predict a tree? |
| [128 · Six marks on a goblet](docs/studies/128-fish/) | Compare a stamp on Mound E with fish signs on tablets. When can we predict the number of strokes on the other face? |
| [129 · Three tablets from one room](docs/studies/129-icons/) | Two surviving endings on J250 point to H-300. Does a shared line name a fish when we control for inscription length? |
| [130 · Four pots of fish?](docs/studies/130-pots/) | A caption points to the wrong tablet. Check the photographs, the four incised pieces, and their distance from the stamped goblets. |
| [131 · Turning the Harappa tablets](docs/studies/131-prisms/) | Follow the diamond as a tablet turns. Test whether the cuts count recovered pieces and see how the pattern changes outside a deposit of sixteen. |
| [132 · Do similar seals share inscriptions?](docs/studies/132-style/) | Compare 55 published carving groups and follow a line from Harappa tablets to two clay discs bearing the imprint of matting at Mohenjo-daro. |
| [133 · What was tied to the clay?](docs/studies/133-cords/) | Compare a Harappa tablet with a probable package sealing, test whether two clay discs share a stamp and reconstruct a damaged impression on a pot. |
| [134 · A carrier by the river?](docs/studies/134-nets/) | Compare a painted fishing scene and a seal from the same excavation square. Test how two forms of the carrying figure occur with fish signs. |
| [135 · Can we predict the reverse?](docs/studies/135-reverse/) | Hold out whole inscriptions, check the two readings of H-218 and score predictions of layout and stroke count separately. |
| [136 · What goes on the fourth face?](docs/studies/136-fourth/) | Compare a four-sided bar with gaming pieces, match the fork and five across three sites and locate a miniature goblet on the excavation plan. |
| [137 · Four and two, or six?](docs/studies/137-spacing/) | Measure the gap between stroke groups on H-719 and eleven seals. Check a goblet drawing cited for three different finds. |
| [138 · Which goblets were in the trough?](docs/studies/138-trough/) | Correct a stamp attribution, check the scale of H-167 and compare a mark on pottery with three signs on gharial tablets. |
| [139 · Two tablets beside a street](docs/studies/139-street/) | Compare the excavation drawings with two damaged inscriptions. Do a bent sign and a pair of ovals identify the animal? |
| [140 · Two strokes and a 27.34 g weight](docs/studies/140-weights/) | Trace a tablet and a possible weight to the same grid cell. Check the mass, conflicting layers and whether the tablet outline predicts the count. |
| [141 · A tree beside the cup](docs/studies/141-measures/) | Compare two impressions of one mould. Check the two-, three- and four-stroke predictions against Harappa findspots and weights from four sites. |
| [142 · One fish, three counts](docs/studies/142-animals/) | Inspect the animals on Harappa tablets, match inscriptions across shapes and separate two prisms assigned the same field number. |
| [143 · What came before four strokes?](docs/studies/143-four/) | Propose a missing sign on H-2106, compare stroke spacing on four prisms and check a disputed link to a stamped goblet. |
| [144 · When does a gap divide the strokes?](docs/studies/144-gaps/) | Check the regional use of two stroke groups, compare two counts for H-2238 and test a match between finds from unit 6560. |
| [145 · Does the person change the sign?](docs/studies/145-figures/) | Compare four human compounds. Follow one ivory rod through two transcriptions and the excavation register. |
| [146 · Where the writing survived](docs/studies/146-context/) | Compare rooms, communities, food and trade across seven regions. Test a recurring stamp on 15 Lothal sealings. |
| [147 · Do three strokes travel with the inscription?](docs/studies/147-crossing/) | Hide the count at six sites. Compare an elephant series on copper, two seals from Room 43 and the round tablets. |
| [148 · Which elephant tablet is text 3349?](docs/studies/148-register/) | Check a disputed museum link and test whether hare or elephant tablets cluster in one part of the city. |
| [149 · Can tablet shape predict the other face?](docs/studies/149-crescent/) | Test a proposed link between a picture and a sign, and trace the sole format exception to two excavated rooms. |
| [150 · Contexts at 332 archaeological sites](docs/studies/150-sites/) | Compare 232 development sites across seven regions and reserve 100 new sites for future tests. [Download the tables](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/site-cohort.zip). |
| [151 · What can a sealing establish?](docs/studies/151-evidence/) | Review administrative evidence at three sites, inspect coverage at 232 and reproduce a three-way language model benchmark. |
| [152 · Artifacts, rooms and writing](docs/studies/152-inventories/) | Search the same source collections in both groups, trace artifacts to their find contexts and retrieve original text editions. |
| [153 · Can we read the fork as grain?](docs/studies/153-grain/) | Compare all eleven inscribed objects from one house with twelve readable Sumerian accounts and test a missing sign. |
| [154 · Does the curve mean six?](docs/studies/154-totals/) | Check counts on both fields of incised and copper tablets and try to recover two known values from 33 Ur III accounts. |
| [155 · When does a fish mean fish?](docs/studies/155-environment/) | Test 20 variants, compare a barley bin with a tablet from the same trench and hide a pair of strokes on 51 seals. |

## Repository guide

- **Neon is the source of truth for the knowledge graph.** [The database workflow](graph/postgres.md) covers updates, private evidence and verified exports. The [graph/](graph/) release connects catalogue entries, signs, observations and tests to the research record. [Download the offline viewer](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/graph/explore.zip), extract it and open `Indus graph.html`. Open the [Egyptian and Tamil comparison](graph/scripts/) to inspect the signs and controls. Try **Landscape** to trace the goblet photographs or **Stroke groups** to find the seals from Chanhu-daro.
- [docs/studies/](docs/studies/) contains the individual reports, plans, sources, proposed readings and results in CSV files. Start with the README inside each study.
- [docs/methods.md](docs/methods.md) explains the identifiers, source versions, filters and reproduction commands. [tools/](tools/) contains the Python scripts. Most calculation checks use the standard library. Image comparisons need the additional packages listed in the methods.
- [docs/figures/](docs/figures/) contains schematic drawings. [docs/](docs/) also holds illustrated PDFs and two interactive viewers. The large source archives, historical working files and private copies of scans stay outside the repository.

## Current work on tablets, seals and pottery

**[Study 155](docs/studies/155-environment/) tests which signs belong together.** A forked fish shape occurs beside the short form of a stroke pair on all 23 eligible seals. A rule learned from seals without fish predicts the pair about as well as the fish variant where both can answer. [Compare the two shapes](docs/studies/155-environment/pairs.svg) and check why two finds from Trench 42 cannot establish a reading for barley.

**[Study 154](docs/studies/154-totals/) tests the proposed number six.** With short strokes worth eight and tall strokes ten, H-904 balances. Two copies of a copper design from different rooms in House II require a negative value for the same curve. [See the marks side by side](docs/studies/154-totals/marks.svg). The result limits one accounting interpretation. The curve remains unresolved.

**[Study 153](docs/studies/153-grain/) follows one tablet and a broken seal plotted together in a house at Harappa.** The fork with four marks on H-2186 recurs in 19 other fields. At Girsu, the same measures vary from three to five with both barley and beer. A grain translation needs independent evidence about the contents. [Room diagram](docs/studies/153-grain/room.svg) · [Twelve readable examples](docs/studies/153-grain/witnesses.csv)

**[Study 152](docs/studies/152-inventories/) applies the same inventory process to all 332 sites.** The 100 reserved sites have their own [records](docs/studies/152-inventories/holdout.jsonl.gz) and [CDLI text editions](docs/studies/152-inventories/holdout.atf.gz). They remain separate during discovery. The [coverage table](docs/studies/152-inventories/coverage.csv) exposes important gaps, including no matched fields for the reserved Indus sites in the pinned sign catalogue. [Query a single site, context or text](docs/studies/152-inventories/access.md).

**[Study 151](docs/studies/151-evidence/) asks whether seals authenticated trade.** A sealed gold account at Malyan provides direct evidence of accounting. At Ebla, a proposed official appears to have a name in common with a cylinder seal. The evidence reviewed does not establish a specific commercial transfer. [Query the evidence](docs/studies/151-evidence/access.md) or inspect the [language model experiment](docs/studies/151-evidence/scores.csv). The graph recovered an additional complete set of sources, but answer accuracy stayed at 4/12 and the model strongly favored the first option.

**[Study 150](docs/studies/150-sites/) expands the archaeological comparison to 332 sites across seven regions.** We have 232 development sites and 100 held out in 75 geographic groups. The release connects dated samples, plant reports, Egyptian site descriptions and regional publications. Sixty-one development sites have links to the Indus field export or CDLI. Only two of six development sites with explicit storage terms have a grain identification on the same dated record. [Download the separated datasets](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/site-cohort.zip) or choose **332 sites** in the [offline graph](graph/).

**[Study 149](docs/studies/149-crescent/) tests whether a sign stands for a pictured animal.** For three recurring seven-sign inscriptions on copper, tablet shape predicts a picture or an isolated sign on 31 of 32 measured records. The one sign we can follow across two such texts leads to different pictures. [Compare the tablets at one scale.](docs/studies/149-crescent/format.svg)

**[Study 148](docs/studies/148-register/) finds a conflict between two elephant tablets.** Both the museum accession and excavation number link text 3349 to M-532. The clearer tablet M-1482 has different numbers. We also tested whether find locations support a local origin for repeated animal designs on copper tablets.

**[Study 147](docs/studies/147-crossing/) recovers a stroke count across sites.** Before sign 705, the most common number of long strokes at other sites gives the right answer in 57 of 60 cases. We also tested the four-sign ending on elephant tablets against seals and checked a possible link between two seals from one room. [See the five examples side by side.](docs/studies/147-crossing/lines.svg)

**[Study 146](docs/studies/146-context/) compares archaeological settings from Gujarat to Anatolia, Egypt, Syria, Iraq, Iran and Israel.** At Ebla, the food accounts and a cluster of sealings belonged to different parts of the palace. At Lothal, a recurring stamp crosses several kinds of closure. The [context graph](graph/schema/) now connects sources in eleven languages to places, communities, documents and physical evidence. Open **Site contexts** in the viewer or search for `kg:topic:barley` to compare a debt, pay, expenditure and an offering.

**[Study 145](docs/studies/145-figures/) traces two readings to one ivory rod from Room 29 at Mohenjo-daro.** On M-161 a person appears beside a crossed shape where M-401 and H-49 show the crossing alone. The opening panels also differ. Tests of four proposed compounds find no whole-line match outside the selected contexts. The Egyptian gesture for “offer” remains an analogy.

**[Study 144](docs/studies/144-gaps/) finds a distinctive two-line layout at Chanhu-daro.** In the digital catalogue, two strokes followed by one occupy an entire line on six of ten comparable seals there and zero of 50 elsewhere. Mahadevan classified the slanted group as a single sign. None of 17 measurable copies of a Harappa design shows as wide a relative gap as H-2207. On H-301 the clearest division is near the top of the marks. Keeping the count and the arrangement separately preserves both observations. [See the diagrams](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/gaps.pdf).

**[Study 143](docs/studies/143-four/) proposes a missing open sign on H-2106.** Four long strokes survive beside a break. In 27 comparison designs that end in the same stroke group, every one has the open sign before it. The other face is harder to restore. The excavation drawings also resolve a comparison of fish prisms and point to a probable error in a goblet reference. [See the drawings and restored sign](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/four.pdf).

**[Study 142](docs/studies/142-animals/) shows one fish with two, three and four strokes on three Harappa prism designs.** The strokes cannot count the animals drawn. H-976 and H-215 have the same comb-like sign and human figure, with different counts. Neither “three fish” nor “fisherman” is established. [Compare the three faces of each prism](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/animals.pdf).

**[Study 141](docs/studies/141-measures/) finds a tree-like image beside the cup and two strokes on H-230 and H-815.** Vats attributes both to one mould. A separate test weakens the idea that the strokes identify individual standard weights. Three strokes occur on 70 of 170 tablet designs, yet none of 601 selected weights falls within 1% of the predicted 41.1 g. A total weighed with several stones remains possible. [See the illustrated comparison](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/measures.pdf).

**[Study 140](docs/studies/140-weights/) traces two strokes on H-321 to a possible weight from the same square and depth.** The carnelian piece weighs 27.34 g, close to twice 13.70 g. One source entry disagrees about the layer. A second, broken weight was also present, and rounded tablets often carry two strokes. A direct link between the marks and the mass remains unproven. [Open the four-page comparison](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/weights.pdf).

**[Study 139](docs/studies/139-street/) returns to the drawings of two faience tablets from houses beside a street at Harappa.** Two outlined ovals are visible at the end of one damaged inscription. A crossed cup fits a gap on the other tablet, although the cross itself remains uncertain. A proposed sign for “crocodile” matches the picture on only one of eight tablets with a specific motif label. [See the two prisms](docs/figures/street-pair.svg) or [download the illustrated report](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/street.pdf).

**[Study 138](docs/studies/138-trough/) traces the goblets in trough 470 to an earlier report.** I withdraw the identification of their stamp as two rows of five. A separate mark common on pottery also occurs in two tablet lines that share the ending `400 740 440`. Four of the five tablets have a gharial label. The fifth, H-1959, offers a check on this prediction. Only one reading is graded Fair or better. [See the tablet comparison](docs/figures/trough-tablets.svg) or [download the illustrated report](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/trough.pdf).

**[Study 137](docs/studies/137-spacing/) finds a separate raised pair on Harappa tablet H-719.** Its two upper strokes sit almost three stroke spacings to the right of the four below. On one seal, M-1833, we can compare a centred stack with a displaced pair in the same impression. The arrangement helps divide the signs. What they mean remains open. [See the annotated photographs](docs/figures/spacing-plates.jpg) or [download the report](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/spacing.pdf).

**[Study 136](docs/studies/136-fourth/) finds a fork with five strokes on a clay tablet and three seals.** A second Harappa tablet, a small bar, may have a similar group alongside rows of two, three and four circles. Comparing five rods from Mohenjo-daro shows why those circles alone cannot tell us how to read the fourth face. [See the plates and excavation plan](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/fourth.pdf).

**[Study 135](docs/studies/135-reverse/) tests the four-stroke prediction on known tablets.** Only three of 45 different three-sign lines have two other designs with the same opening. In all three cases the two disagree about the number. On H-218 the older edition and the visible marks favour two where the digital catalogue gives three. That single disputed count changes two scores. [See the illustrated comparison](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/reverse.pdf).

**[Study 134](docs/studies/134-nets/) finds a painted fishing scene and a two-sign seal in the same 100-foot square at Harappa.** The [trench plan](docs/studies/134-nets/square0.jpg) and field entries put limits on how closely we can connect them. A carrier with two hanging ends and a marked fish are visible on H-73. The word “fisherman” remains a guess. The [illustrated report](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/nets.pdf) shows how to test a prediction about a tablet’s other face.

**[Study 133](docs/studies/133-cords/) follows a fork and three strokes from a Harappa tablet to a probable package sealing at Mohenjo-daro.** The [back of the clay](docs/studies/133-cords/cord.jpg) bears knotted cords and matting. On a pot from Kalibangan, two seal parallels suggest a fork where only a stem survives. A nearby counterexample keeps that restoration uncertain. The [illustrated report](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/cords.pdf) shows what we can infer about use and which marks remain unread.

**[Study 132](docs/studies/132-style/) tracks a carrying figure beside three strokes.** The same two signs appear on seals, Harappa tablets and [two clay discs with woven impressions](docs/studies/132-style/#a-house-facing-first-street) found in different rooms of one building. The evidence for a workshop signature is weak. A [two-sided seal](docs/figures/style-links.svg) shows how complete lines could recur in different combinations.

**[Study 131](docs/studies/131-prisms/) follows the marks as a prism turns.** On sixteen tablets from Harappa the carrying figure and diamond each have three strokes. The open outline has four even when it changes position. [Compare the three layouts](docs/figures/prisms-turn.svg) and the [photographed tablets](https://www.harappa.com/slide/sixteen-three-sided-tablets).

**[Study 130](docs/studies/130-pots/) traces a proposed reading of “four pots of fish” to H-912.** [Two excavation photographs](docs/studies/130-pots/#where-the-four-tablets-were-found) show the area northwest of the stamped goblets. The fish and vessel change places. The count stays at the edge. One excavation group accounts for nearly all the repetitions.

**[Study 129](docs/studies/129-icons/) connects three tablets to one excavated room.** A [fish picture and a fish-shaped tablet](docs/figures/icons-room.svg) were found at depths an inch apart. A rectangular fragment shares signs with the fish-shaped object, but [a rectangle from another mound](docs/figures/icons-match.svg) matches both faces. Matching inscription lengths weakens the proposed reading “fish.”

**[Study 128](docs/studies/128-fish/) follows a possible fish sign from a goblet to two-sided tablets.** [Six strokes or two by a fish](docs/figures/fish-pairs.svg) can accompany three marks by a vessel on the other field. Seven records meet the original conditions and all have three. Three distinct designs survive checks for damage and copies. Admitting the reverse order adds a worn tablet with four. This gives us a prediction to test on a new tablet.

**[Study 127](docs/studies/127-leaf/) tests a proposed reading of a tablet with a kneeling figure at a tree.** Cover the vessel and four strokes on M-478 and the rest of the line appears on seal M-830. [Another seal pair and an ivory rod](docs/figures/leaf-seals.svg) support the same division. A Harappa tablet appears to carry both parts on separate faces, subject to a stroke-height difference and a photograph check. “Four pots offered” goes beyond what we can verify.

**[Study 126](docs/studies/126-enclosure/) traces both goblet designs to possible parallels in one enclosure.** At Mohenjo-daro two seals found in one enclosure have three peaks beside either a box or a striped triangle. Compare the [marks in their original orientations](docs/figures/enclosure-faces.svg). The seals add a baseline and stems to the angles on the Harappa goblets. Neither pairing is preserved in the tablet sample.

**[Study 125](docs/studies/125-axe/) tests a proposed mountain name.** All seven seals with three peaks beside an upright striped triangle came from Mohenjo-daro. That concentration is common when we compare similar seals that already have peaks. A possible match on a copper axe at Chanhu-daro raises a different question. The excavator thought he saw two more signs than the catalogue line records. [Five comparisons](docs/figures/axe-five.svg) suggest a way to test the next mark.

**[Study 124](docs/studies/124-band/) predicts a stemmed square on a broken tablet.** On H-1800, about 7 mm of surface survives beyond three strokes on the other side. Two older tablets use that much space for a tree and another for an animal. [The excavation grid](docs/figures/band-trench.svg) places two of the comparison tablets in the same trench and stratum as the stamped goblets, in separate squares. [See the view down the trench beside the goblet marks](docs/studies/124-band/#the-photographs-from-the-goblet-trench).

**[Study 123](docs/studies/123-tree/) follows the peaks onto Harappa tablets.** All four distinct relief-tablet designs with three triangles carry a plant label. The two better-preserved examples both include a striped triangle too. On H-2021 we can compare two written faces and a tree. One three-sign ending occurs on another tablet with four strokes on the back.

**[Study 122](docs/studies/122-landscape/) compares the goblet stamps with the landscape.** Early and recent views of Mound F show the old Ravi channel traced by trees. The three sharp angles fit the local horizon poorly. A published “high mountains” proposal fits one goblet if we accept the editor’s reading order and identification of the open angles with closed peaks. The other goblet carries a different second sign. [View the photos and marks together](docs/landscape.pdf).

**[Study 121](docs/studies/121-two-faces/) links a tablet to a seal at Mohenjo-daro.** Keep the first three and last two signs on face A of M-471. Replace the doubled figure between them with the last three signs of face B. This gives the full eight signs of seal M-1085. We can now compare this middle group with a fish-shaped sign in the same position on another seal. The match tells us where to try dividing the text. Its meaning is open.

![Both sides of M-471 and seal M-1085 in catalogue order](docs/figures/faces-join.svg)

[Study 120](docs/studies/120-columns/) proposes a two-sign reading for worn tablet M-540. Its number places it among copper tablets, but a correction in the back of the catalogue links it to relief tablets with a complex cross. The likely last sign is a frame with short internal strokes. [Measurements on seven other tablets](docs/studies/120-columns/layout.csv) support the outline. A new photograph could test the interior.

![Proposed two signs on M-540, alongside M-457 and examples with different endings](docs/figures/columns-reading.svg)

[Study 119](docs/studies/119-goblets/) separates the angles stamped on pottery from the rounded shapes on four tablets. Both have the same digital code. On seals outside Harappa, the box on one goblet follows a row of peaks in all seven cases. The striped triangle on the other goblet is the most frequent alternative after those peaks. A [reconstruction of H-690](docs/studies/119-goblets/capacity.csv) gives about 710 mL at the rim. The proposed reading “three measures” still needs a second measurement and an independent unit.

![Vats drew open angles. Two transcriptions group them differently, with rounded cups or joined peaks.](docs/figures/goblets-angles.svg)

[Study 118](docs/studies/118-comb/) finds support for the striped chevron that Mahadevan printed on H-802 in 1977. The reading connects the tablet to seal H-441 and two related tablets. On M-391, two agreeing parallels would supply the wrong sign. [The test on other seals](docs/studies/118-comb/calibration.csv) shows when that method works and how rarely it can be used.

![The first four signs on M-7, H-659 and M-391. Two matching neighbours can surround different signs.](docs/figures/comb-seals.svg)

[Study 117](docs/studies/117-companions/) weighs two doubtful signs proposed in 1977 for broken copper tablet M-594. The first is probable. The marked fish after it depends on just one complete parallel. Four tablets from Harappa with the same opening also share the arrangement of a second field, even when the number of strokes changes.

![M-594, M-1548 and M-1549. Proposed restorations are shown in rust.](docs/figures/companions-tablets.svg)

[Study 116](docs/studies/116-strokes/) finds a possible division on a Harappa seal. The three strokes after the fish also finish a line on a copper tablet at Mohenjo-daro. The seal adds two shorter strokes and a diamond. An independent check at Lothal rules out reading the two strokes as the exact number of surviving stamp impressions.

![Five signs on a copper tablet in one city and a longer steatite seal inscription in another.](docs/figures/strokes-bridge.svg)

[Study 115](docs/studies/115-hoard/) predicts an arrow before a fish and comb on the broken tablet H-2150. On the opposite face, two similar tablets suggest an X where others would allow a fish. The proposed restoration of H-2151 is less certain. Hiding signs on intact tablets shows how much the method relies on a surviving copy.

![Complete readings on two Harappa tablets and proposed missing signs in dashed frames on H-2150 and H-2151.](docs/figures/hoard-fragments.svg)

[Study 114](docs/studies/114-metal/) connects a Harappa tablet to a small seal at Mohenjo-daro and a longer text at Lothal. The paired wheels also appear in a different inscription on tools. The other Mohenjo-daro seals with paired wheels are ordinary in size. The three proposed tool copies are on tin-rich implements, but only one gives a strong visual match.

![The shared group on the tablets and the longer inscription on an axe and a seal.](docs/figures/metal-wheels.svg)

[Study 113](docs/studies/113-pieces/) follows one three-sign inscription from Harappa tablets to seals at Lothal and Mohenjo-daro and a possible gaming piece at Kalibangan. The signs stay in order while the animal changes. The worn gaming piece adds a fourth site, but the three strokes do not match its original four projections.

![A shared group of signs on a Harappa tablet, a Kalibangan piece and two seals.](docs/figures/pieces-group.svg)

[Study 112](docs/studies/112-stand/) asks whether a mark in front of an animal belongs with the signs above it. [Two seals from Bhirrana](docs/figures/stand-pair.svg) show a fork with six strokes together or in two groups of three. On a Kalibangan seal and a Harappa tablet, an arrow and fish accompany six strokes in different layouts. This supports comparing counts across layouts while leaving the subject of the count open.

[Study 111](docs/studies/111-layers/) follows the same three signs across four small steatite tablets at Harappa. Two ovals from the same square at the same depth differ between two and four strokes. A second pair differs between three and four. A house and a workshop dump each have more than one count. The evidence favors a field that can vary alongside a repeated designation. Its economic or social meaning remains unknown.

![The same three signs recur on two rectangles in M10/20 and two ovals in M11/16.](docs/figures/layers-pairs.svg)

[Study 110](docs/studies/110-panels/) links three faience pieces to one room at Harappa. They all show two strokes beside an open sign. Only two show a fish. The other readable pieces on the excavator’s list of scattered finds for the same trench and stratum show three strokes. The objects also differ in shape, and the room finds came from different depths. We can now test whether the same field follows an object type or a find group across other excavations.

[Study 109](docs/studies/109-grids/) compares Harappa tablets with closely related seal inscriptions. The H-1951 tablet has eight cells in each grid where seal H-49 has six. Both versions have the same catalogue code. A second comparison separates two signs from a picture on H-199 and corrects its findspot using the excavation register.

![The two grids on H-49 and M-401 have six cells apiece. M-1080 and H-1951 have eight cells per grid but different stroke heights.](docs/figures/grids.svg)

[Study 108](docs/studies/108-five/) follows a group of five strokes and paired loops from Harappa tablets to Mohenjo-daro seals. The most common sign before the loops gives the wrong prediction on both comparison tablets. Two pairs of seals share unusual signs at nearly identical recorded levels. The excavation plans limit what we can infer about the people who used those buildings.

![The two seals from location 70 share a human figure. The two from location 74 share a marked vessel shape.](docs/figures/five-seals.svg)

[Study 107](docs/studies/107-vessels/) tests whether strokes on jars can tell us how to read similar groups on tablets. Three large Harappa vessels fit about 40 litres per stroke under one disputed reading. On H-373, even a cylinder twice the apparent height and diameter falls short of the smallest prediction. On tablets, two strokes inside a longer inscription can stay fixed while the count in another field changes from three to four.

![Five strokes between fork and loops are paired with three and six on two tablets. The third needs an image check.](docs/figures/jar-tablets.svg)

[Study 106](docs/studies/106-impressions/) checks a change from one tall stroke to two on H-129 and M-723. Two short marks stay in place. Could a stroke indicate a standard weight? Three Kanmer discs weigh 15.0, 15.0 and 15.7 g. They fit one regional range, but their dimensions predict mass nearly as well. The proposed three-stroke counterpart lacks a verified field number or weight.

![One and two tall strokes between the same pairs of signs on H-129 and M-723.](docs/figures/tall-bars.svg)

[Study 105](docs/studies/105-provenance/) corrects an earlier identification. The number 4309 is visible on H-173, the blurred cylinder beside the seven-stroke tablet H-174 in the catalogue. The excavation account puts H-174 on a different mound. A [source table](docs/studies/105-provenance/corrections.csv) keeps the conflicting records visible.

![Preferred links between H-173, H-174, their field numbers and Mounds F and D.](docs/figures/harappa-numbers.svg)

[Study 104](docs/studies/104-horn/) compares three strokes on a Harappa seal with four on a Lothal seal. The two openings occur with the same four endings and can also stand alone. A [photograph of Dholavira 9697](https://archive.org/details/dholavirareportpreliminaryjan2015_860_K/page/n283/mode/1up) supports four where one catalogue gives three. The pattern tells us where a contrast occurs. To tell a quantity from a category, we still need evidence of what was marked.

![H-70 and L-20 show the same fork and wedge with three or four intervening strokes.](docs/figures/fork-wedge.svg)

[Study 103](docs/studies/103-rods/) asks whether the group in brackets means **rhinoceros**. All five tablets with this group as their only recorded inscription carry the animal in the catalogue. Four come from Mohenjo-daro and one from Harappa. The same scene could have been copied. The group also occurs inside longer lines on three tablets with no confirmed rhinoceros. On a broken piece, M-2019, the excavation report identifies the animal but the editors disagree about the signs.

![The group in front of a rhinoceros on M-447 occurs inside a longer line on M-2030.](docs/figures/rhino.svg)

[Study 102](docs/studies/102-bangles/) compares two tablets with the same reverse. Two tall strokes before the loops on H-306 give way to three short strokes after them on H-924. Both arrangements also appear on seals at Lothal. **Two short cuts above one** is the candidate for an unresolved position on H-845 and H-1151. Neither surface has confirmed it.

![Two Harappa tablets have different arrangements of marks around the loops and identical other fields.](docs/figures/loop-order.svg)

[Study 101](docs/studies/101-cross/) compares three tablets with the same four recorded signs. The first two came from one trench. Their other faces differ even though both pieces are flat. The third, a prism, has a fish on an additional face. The [new prediction for H-2110](docs/studies/101-cross/#a-prediction-for-h-2110) concerns a damaged position after the first two signs.

![H-303, H-917 and H-2204 share four signs and have different writing on another face.](docs/figures/three-tablets.svg)

![Four tablets in Harappa square M 10/20 with the same count and different recorded outlines on a single figure.](docs/figures/mound-f.svg)

Can the signs labelled 176 and 178 be distinguished on the original surfaces? [Three catalogue entries lead to the same two historical negatives](docs/studies/099-size/photographs.md). A second open question is whether the chipped edge of [H-2098, field H96-2792](docs/studies/098-harappa/) preserves the predicted two strokes. Both checks can change how many independent examples support a proposed reading.

## Downloads

- [Seven-site study](docs/studies/146-context/) · [Observations CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/146-context/observations.csv) · [Regional vocabulary CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/146-context/lexicon.csv)
- [Knowledge graph viewer · ZIP](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/graph/explore.zip) · [SQLite database · gzip](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/graph/indus.sqlite.gz) · [Guide, example queries and CSV export](graph/)
- [Does the person change the sign? · Three-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/figures.pdf) · [One rod, two readings · SVG](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/figures/figures-cross.svg) · [Compared objects · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/145-figures/objects.csv)
- [When does a gap matter? · Five-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/gaps.pdf) · [Stroke spacing · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/144-gaps/spacing.csv)
- [What came before four strokes? · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/four.pdf) · [Finds by excavation unit · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/143-four/objects.csv)
- [One fish, three counts · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/animals.pdf) · [Illustration checks · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/142-animals/observations.csv)
- [A tree beside the cup · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/measures.pdf) · [Weight series · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/141-measures/spectrum.csv)
- [Two strokes and a 27.34 g weight · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/weights.pdf) · [Local comparisons · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/140-weights/comparisons.csv)
- [Two tablets beside a street · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/street.pdf) · [Object records · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/139-street/inventory.csv)
- [The goblets in trough 470 · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/trough.pdf) · [Tablet comparisons · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/138-trough/groups.csv)
- [Four and two, or six? · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/spacing.pdf) · [Stroke measurements · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/137-spacing/offsets.csv)
- [What goes on the fourth face? · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/fourth.pdf) · [Seven objects · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/136-fourth/fives.csv)
- [Can we predict the reverse? · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/reverse.pdf) · [Alternative readings · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/135-reverse/sensitivity.csv)
- [A carrier by the river? · Five-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/nets.pdf) · [Matched groups · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/134-nets/contrast.csv)
- [What was tied to the clay? · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/cords.pdf) · [Restoration tests · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/133-cords/restoration.csv)
- [Do similar seals share inscriptions? · Five-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/style.pdf) · [Seal register · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/132-style/members.csv) · [Tablet links · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/132-style/tablet.csv)
- [Turning the Harappa tablets · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/prisms.pdf) · [Prism register · CSV](docs/studies/131-prisms/layout.csv)
- [Four pots of fish? · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/pots.pdf) · [Excavation register · CSV](docs/studies/130-pots/finds.csv)
- [Three tablets from one room · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/icons.pdf) · [Twelve catalogue comparisons · CSV](docs/studies/129-icons/links.csv)
- [Six marks on a goblet · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/fish.pdf) · [Tablet fields · CSV](docs/studies/128-fish/fish.csv)
- [Four strokes beside a tree · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/leaf.pdf) · [Object register · CSV](docs/studies/127-leaf/objects.csv)
- [Two goblets and four seals · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/enclosure.pdf) · [Seal register · CSV](docs/studies/126-enclosure/seals.csv)
- [The axe and the peaks · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/axe.pdf) · [Object comparisons · CSV](docs/studies/125-axe/objects.csv)
- [A square at the break · Five-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/band.pdf) · [Tablet measurements · CSV](docs/studies/124-band/spacing.csv)
- [Three peaks and a tree · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/tree.pdf) · [Linked objects · CSV](docs/studies/123-tree/links.csv)
- [The view from Harappa · Four-page photo comparison](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/landscape.pdf) · [Original photos and sources](docs/studies/122-landscape/sources.csv)
- [Two faces of M-471 · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/two-faces.pdf) · [Matching inscriptions · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/121-two-faces/alternatives.csv)
- [A probable reading for M-540 · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/columns.pdf) · [Tablet measurements · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/120-columns/layout.csv)
- [Three marks, three measures? · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/goblets.pdf) · [Capacity estimates · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/119-goblets/capacity.csv)
- [The comb on Harappa tablets · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/comb.pdf) · [Masked sign tests · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/118-comb/masked.csv)
- [The broken copper tablet · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/companions.pdf) · [Object readings · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/117-companions/witnesses.csv)
- [Where the tablet line ends · Five-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/strokes.pdf) · [Seal and tablet matches · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/116-strokes/bridges.csv)
- [Two broken tablets and the Harappa hoard · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/hoard.pdf) · [Tablet register · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/115-hoard/register.csv)
- [Three tools and two wheels · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/metal.pdf) · [Objects and inscriptions · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/114-metal/witnesses.csv)
- [What could the three strokes count? · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/pieces.pdf) · [Kalibangan finds · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/113-pieces/ledger.csv)
- [Where does the inscription end? · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/stand.pdf) · [Tablet comparisons · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/112-stand/neighbours.csv)
- [One inscription, three counts · Four-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/layers.pdf) · [Finds and excavation evidence · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/111-layers/ledger.csv)
- [The two grids and the room at Harappa · Three-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/panels.pdf) · [Excavation register · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/110-panels/rooms.csv)
- [Six cells or eight? · Three-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/grids.pdf) · [Objects and findspots · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/109-grids/objects.csv)
- [Two pairs of seals · Three-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/five.pdf) · [Seal pairs by findspot · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/108-five/pairs.csv)
- [What fits in a Harappan jar? · Three-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/vessels.pdf) · [Paired tablet counts · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/107-vessels/paired.csv)
- [What do the tall strokes measure? · Three-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/impressions.pdf) · [Dholavira sealing register · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/106-impressions/register.csv)
- [Two tablets, two mounds · Three-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/provenance.pdf) · [Object corrections · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/105-provenance/corrections.csv)
- [The fork and the wedge · Three-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/horn.pdf) · [Seal comparisons · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/104-horn/endings.csv)
- [The rhinoceros and the rods · Three-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/rods.pdf) · [Compare seven records · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/103-rods/crosswalk.csv)
- [Overlapping loops on tablets, seals and bangles · Illustrated PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/bangles.pdf)
- [Three Harappa tablets and the disputed reading of H-304 · Three-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/cross.pdf)
- [One shape comparison with Linear B and Sumerian · One-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/comparison.pdf) · [All 637 sign matches · CSV](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/studies/100-comparison/matches.csv)
- [Four tablets from one square · Two-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/mound-f.pdf)
- [Compare original photographs · ZIP](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/plate-viewer.zip) — Extract the HTML, open it and select **Load archive photographs**. The diagram works offline. The photographs require Internet Archive access. [Offline option](docs/methods.md#compare-the-photographs)
- [A chipped tablet at Harappa · Two-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/harappa.pdf)
- [Four seals and a proposed division · One-page PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/four-seals.pdf)
- [Illustrated field notes · PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/field-notes-95-96.pdf)
- [Progress review · PDF](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/progress.pdf)
- [Interactive viewer · ZIP](https://raw.githubusercontent.com/BRBCoffeeDebuff/indusLongRunningWorkflow/main/docs/indus-comparison.zip) — Extract the ZIP and open `compare.html` in a browser. Select **Shared ending** to see a four-way comparison.
- [All documentation, figures, tables and code · ZIP](https://github.com/BRBCoffeeDebuff/indusLongRunningWorkflow/archive/refs/heads/main.zip) — Start with `README.md`. The viewer is in `docs/compare.html` and works offline.
