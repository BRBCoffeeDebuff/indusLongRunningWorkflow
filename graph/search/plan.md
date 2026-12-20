# Development search pilot

Decision to inform before measuring retrieval. Does adding multilingual similarity to a lexical baseline find more of the required evidence in five results? Separately, is approximate indexing faster than exact distance at this size?

* Use the 12 English questions and their original required record sets from [Study 151](../../docs/studies/151-evidence/questions.csv). Pair with the [12 exploratory renditions](queries.csv) written for this check. They test six other languages and reuse the same answers. No new independent questions. No translation by a domain expert. Do not tune on the rankings.
* Search every explicitly development-tagged context observation and interpretation with a direct citation and a matching development case. Return the original citation, location and caveat. Exclude site bundles and administrative metadata, bibliography-only hits, raw transliterations, unassigned evidence and all reserve rows. Use no answer keys or site filters in ranking.
* Compare BM25, exact cosine on locally encoded multilingual E5-small passages and reciprocal rank fusion (top 30 per list, constant 60). Report all required records in five as primary, first result and record recall as diagnostics. Keep failures visible. Test identifiers separately. Do not treat retrieval as archaeological support.
* Compare database-side exact and approximate neighbour searches on an isolated Neon branch using the same passage vectors. Keep production unchanged. Timing excludes model work, networking, and initial indexing. Record actual plans, top-five overlap, and limitations.

## Additional test after inspecting results

On the English Ebla owner question all three methods put the proposed identification in first place and missed one of its premises. Test a single graph expansion on each ranking. For each ranked item insert its direct observation premises, then its explicit account comparisons in either direction. Keep only same-site records within the permitted search population, preserve the original similarity order within each tier and skip duplicates. Stop at five unique records, so a related record can also push a required item out. This extension is exploratory.
