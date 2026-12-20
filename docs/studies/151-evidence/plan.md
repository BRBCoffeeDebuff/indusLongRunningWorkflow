# Comparative pilot protocol

**Question.** Does a site with seal evidence, a reported metrological standard and an exchange argument also produce administrative evidence tied specifically to sealing? A second, stronger hypothesis requires an independently documented transaction associated with that seal. The two hypotheses have different failure conditions.

The research frame remains [Study 150](../150-sites/plan.md). Screen development only. A broad lead is the intersection of three named record sets within a site. A narrower match must also share a named phase, then the same documented spatial unit and scope at room scale or finer. Phase names must denote a bounded event or phase. Exclude broad tradition labels. A common room still does not imply a transaction. Retain a name correspondence as a lead pending identification. A sealed account is object-level evidence for accounting, even if excluded by the three-way screen. Neither suffices to prove a commercial transfer.

This is an exploratory, author-designed pilot. Records, questions, keys, comparison edges, retrieval and inference code were [hashed locally](pilot.sha256) before the model trial. This is not independent preregistration. The site screen uses separate manual coding and does not enter model inputs.

## Closed corpus

Use the same English paraphrases for all arms, including summaries of regional sources. Exclude answer options from retrieval, and exclude question keys, required IDs, source caveats, hypothesis screens, results and evaluation labels from the prompts. Two inference calls per question. First select an answer from four options. Separately select the most relevant of the four retrieved records without seeing the chosen answer. Each arm gets four records and a 768-token cap. Metadata costs tokens. Each question has three independently varying factors across arms in the full comparison, namely indexing, retrieval and display. This design cannot attribute effects to just one of them.

1. Search all publication summaries with BM25, k1 1.2 and b 0.75.
2. Add half the inverse document frequency for each query term also present in the phase, domain, scope or locus fields. Display these fields.
3. Keep the first two structured hits. Add one-hop neighbors on premise or comparison links in structured rank order, then backfill. Show roles and links between returned records. Do not give the model an edge verdict.

Reorder the retrieved set by a hash of the question and record ID. Rotate arm order between questions and repeats. Use the same model with greedy constrained A–D logits. Report first-pass correct answers, relevant single record selections, joint successes, required records returned, full sets returned, difference-question successes, duplicate agreement and median first-pass wall time. Count repeats only for stability. Differences include one actual reported count conflict, differences in attribution and chronological scope, and a challenged function. They do not constitute four proven factual contradictions.

No live-web comparison, free generation, independent citation-entailment assessment, expert grading, translation claim or confirmatory significance test. The graph arm is an in-process projection of the evidence and premise/comparison links, checked against the released graph. It measures neither MCP overhead nor live database latency.
