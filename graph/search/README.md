# Finding evidence in the Indus graph

**Start with a literal identifier for a known object. Use multilingual embeddings for a question in prose. Follow the resulting observations, comparisons and stated premises back to their sources.** For the original set of 393 cited passages, an approximate nearest-neighbour index gave no measurable advantage in our small timing check.

[Query tool](../../tools/evidence_search.py) · [Pilot choices](plan.md) · [Question pairs](queries.csv) · [All rankings and misses](ranks.csv) · [Neon plans and timings](timing.json)

## Search a verified export

Run from the repository root with Python 3.12. The first two searches use the standard library.

```sh
python3 tools/evidence_search.py --exact H-2186
python3 tools/evidence_search.py --site I33 --expand "different impressions L-193"
python3 -m pip install numpy==2.3.5 onnxruntime==1.22.1 tokenizers==0.21.4
python3 tools/evidence_search.py --mode dense --expand "هل تثبت آثار الحبال محتوى الطرد؟"
```

The third search asks whether cord impressions establish a package’s contents. The optional model runs on the local CPU. Each new dense or hybrid process downloads approximately 135 MB of pinned weights and tokenizer data into memory unless you supply `--model-dir` with `tokenizer.json` and `onnx/model_quantized.onnx`. [Files and revision](https://huggingface.co/Xenova/multilingual-e5-small/tree/761b726dd34fb83930e26aab4e9ac3899aa1fa78) · [Model card](https://huggingface.co/intfloat/multilingual-e5-small). Both files are checked against SHA-256 before loading. No questions or evidence are sent to a model service.

For a persistent read-only MCP server, install `mcp==1.29.0` and run `python3 tools/evidence_search.py --mcp --mode dense --expand`. Call `find_evidence(query, site_id, kind, exact)`. Only the question is required. With a local model directory, initialization needs no network. Keep the server open to reuse its in-memory passage vectors. Restart after a verified release. Exact matching bypasses semantic ranking and graph expansion. It searches literal identifiers in the selected passages. For an exhaustive object or writing search use [the inventory tools](../../docs/studies/152-inventories/access.md) and [sign queries](../postgres.md).

### Scope and safeguards

* The search tool reads a checksum-verified export of the production Neon graph. As of [Study 155](../../docs/studies/155-environment/) it includes **452 context observations and 27 interpretations** across the 232 development sites. Try `python3 tools/evidence_search.py --exact H-930` for the published count and alternative. To reproduce the pilot, `search_pilot.py` checks the original 380 observations and 13 interpretations from Studies 150, 151 and 153 against their original passage checksum. Each has a direct published citation and joins to its development case. A site-level summary can cover multiple deposits. An interpretation remains labelled as such.
* Each passage includes the site, statement, available locus and phase, selected context and codes, and caveat. Results return graph IDs, citations, locators, edition links where available and the IDs of related evidence. Use `--kind context_observation` or `--kind interpretation` to filter. Same-site graph expansion follows the recorded premises first, then comparisons, including disagreements. It can displace another relevant result.
* Only explicit development observations and interpretations enter the model. The reserve has no entries in this index. This is a workflow safeguard on public data. Raw ATF, unassigned legacy records, source scans, unreviewed inventory blocks, hypotheses and evaluations are outside this pilot. The tool always returns the nearest available dense hits even for a poor question. A rank does not indicate that an archaeological claim is true.

### Spot checks after Study 155

I ran the pinned multilingual model on all 479 eligible passages. The following questions use `--mode dense --expand` with a site filter. Each test uses the first five returned passages, including linked evidence. These are exploratory checks after inspecting the study. The original 393-passage benchmark stays fixed.

| Site | Question | What appeared |
|---|---|---|
| I19 | Was the barley stored at the same time as the tablet in Trench 42? | H-1986 first, the barley context second. The catalogue gives 3C for the tablet and the archaeobotanical work gives 4/5 for the bin. |
| I19 | ¿Dónde se encontró la cebada carbonizada? | The barley context ranked third and H-1986 fourth. The first two hits were unrelated to the bin. |
| I19 | کیا ہڑپہ کے گودام میں اناج ملا تھا؟ | The relevant granary passage was missing from all five results. An empty or irrelevant result cannot establish an absence of grain. |
| I42 | Which seal came from First Street? | M-199 first, followed by the two comparisons from rooms in Block 7. |

For the Urdu question about grain in the proposed storehouse, `python3 tools/evidence_search.py --site I19 --exact granary` recovers both the observation and its interpretation. Use the [excavators' account](https://www.harappa.com/answers/have-recent-excavations-provided-more-clues-so-called-granaries-what-was-their-purpose) to distinguish evidence about that building from barley found elsewhere. The [study's external controls](../../docs/studies/155-environment/environment.csv) without a development site can be retrieved through the [Neon query](../../docs/methods.md#study-155).

### Spot checks after Study 154

On the 446 passages available at Study 154, the following exact vector searches used a site filter and no graph expansion. These questions were written after reviewing the evidence. They are outside the original benchmark.

| Site | Question | Observed results |
|---|---|---|
| I42 | Deux tablettes en cuivre de la maison II, pièces 7 et 10 | M-511 and M-512 ranked first and second. |
| I19 | Welche Tafel zeigt fünf kurze und drei lange Striche? | H-930's catalogue record ranked first. The conditional alternative with five and three ranked second. Keyword search had no hits. |
| I42 | Quel sceau donne un total de 61 ? | The proposed reading of M-331 ranked first. [The calculation](../../docs/studies/154-totals/) depends on which signs count. |

The German result illustrates a risk. The first match alone has four and two. Inspect the cited alternative before answering. Reproduce with `python3 tools/evidence_search.py --mode dense --site I19 "Welche Tafel zeigt fünf kurze und drei lange Striche?"` and substitute the other sites and questions as needed.

## Retrieval experiment

I reused the [12 English questions and their predetermined required record IDs](../../docs/studies/151-evidence/questions.csv). I also wrote versions in Arabic, French, German, Italian, Persian and Turkish. These are paired probes of the same questions. Each column below counts questions for which **all required graph records appeared in the first five hits**. There were 24 required record occurrences per language group. Some alternative records may convey similar information. The metric only credits the specified IDs.

| Method | English | Other languages | English records | Other records |
|---|---:|---:|---:|---:|
| BM25 keyword | 10/12 | 6/12 | 22/24 | 13/24 |
| Exact vector | 11/12 | 9/12 | 23/24 | 21/24 |
| Reciprocal rank fusion | 10/12 | 9/12 | 22/24 | 20/24 |
| Keyword with linked records | 12/12 | 6/12 | 24/24 | 13/24 |
| Exact vector with linked records | 12/12 | 12/12 | 24/24 | 24/24 |
| Fusion with linked records | 12/12 | 10/12 | 24/24 | 21/24 |

**The last three rows are exploratory.** I added the expansion after inspecting a failure. On Q06 the three original English rankings found the proposed rank of a cylinder owner at Ebla but missed the record that a matching name appears in administrative documents. Following the proposal's two explicit premises recovers the name on the seal and the reported documentary parallel. Both accounts depend on the same author. Two people could share a name. A citation-backed answer should make both limits clear.

The original exact vector ranking put a required item first on **8/12 English** questions and **9/12 other** versions. Fusion gave 10/12 in both. Better coverage at five need not mean a better first hit. This small example tests evidence retrieval. It does not measure translation, generalization to new cultures, citation correctness, or end-to-end answer quality. Try new questions with independently judged answers before choosing a default for all users.

### Do we need an approximate index?

I used **temporary** vector tables on a separate Neon branch, PostgreSQL 18.7 with pgvector 0.8.7. The production database has no new vector extension, search index or embeddings. The existing production indexes cover graph identifiers, types and traversal. A separate production correction is described below.

| Search plan | Median | 95th percentile |
|---|---:|---:|
| Exact scan, ordinary planner | 0.090 ms | 0.098 ms |
| Table with HNSW, planner chose a scan | 0.092 ms | 0.101 ms |
| Exact scan, sequential scans discouraged | 0.096 ms | 0.112 ms |
| HNSW index scan, sequential scans discouraged | 0.100 ms | 0.113 ms |

The planner selected the full scan by default. The indicated plans are for a sample query. The explicit HNSW check returned all 120 of the exact top-five positions as a set across 24 questions in the recorded round. One warm-up and ten alternating measured rounds per question give 240 measurements per method. These are warm database timings for 393 vectors with 384 coordinates rounded to six decimal places, cosine distance, default HNSW build settings and `ef_search=40`. The HNSW index used 819,200 bytes. Timing excludes network, embedding, result serialization to the client and index construction. Recheck with representative load and site filters after adding full passages. This is too little data for a reliable latency advantage either way.

### Reproduce

The [pilot script](../../tools/search_pilot.py) verifies the saved ranks. The lexical baseline uses Unicode word tokens, BM25 with k1 1.2 and b 0.75, no stemming, and one vote per query term. The vector method uses multilingual E5-small with query and passage prefixes, masked mean pooling and unit normalization. Candidate embeddings use batches of eight, queries one at a time. Fusion uses the top 30 from each list with constant 60. Ties are ordered by graph ID. Exact and graph-assisted searches run inside the same development-only population. No branch or model credentials are needed for local retrieval.

```sh
python3 tools/search_pilot.py --vectors /tmp/indus-search.npz
python3 tools/search_timing.py /tmp/indus-search.npz > /tmp/indus-scan.sql
python3 tools/search_timing.py /tmp/indus-search.npz --force > /tmp/indus-index.sql
```

The timing generator just prints SQL. Use a disposable branch with pgvector available and a direct connection. Each script wraps its scratch work in a transaction ending in rollback. The two [stored plans](timing.json) list row numbers in the sorted passage array, starting at zero. Question IDs 0–11 are English, 12–23 are the paired versions. Repeated runs can differ. Use the model and export from this commit for comparison.

### What to build next

Retain graph and identifier lookups for object codes, rooms and exact sign sequences. Add derived passage rows for **individual** catalogue descriptions, source-language excerpts and translations. Store the source node, locator, language, version, text hash, model revision, evidence role and partition. Keep original and translated versions together when scoring and deduplicate citations. Refresh changed rows after a verified update. Keep separate retrieval populations for development and sealed evaluation. Compare an exact vector scan and indexed full-text search before adding approximate vector indexing. Measure p95 latency, filtered recall and disagreement coverage with real workloads.

**Data correction made during this audit.** Study 153's interpretation of P315709 inherited Harappa from a hard-coded site. The cited record and edition are from Girsu. I corrected `kg:reading:153:ledger` in Neon to N303380 and changed the builder to inherit the source observation's site. The previous snapshot is recoverable in commit `60df6af`. All IDs, source rows, readings, links and the other five graph tables are unchanged. The pilot was rerun after correction.
