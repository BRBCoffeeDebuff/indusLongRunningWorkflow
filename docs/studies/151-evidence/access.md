# Query and reproduce Study 151

Neon production is authoritative. This study is additive. No reclassification of earlier graph entries is implied. The [registry](../../../graph/schema/) maps local details to the broader graph classes. Keep the detailed kind or role in queries. An interpretation and a hypothesis both map to `claim`.

## A read-only MCP client

From a checkout with Python 3.12, install `mcp==1.29.0` in your environment. Run `python3 tools/check_evidence_mcp.py` from the repository root to exercise all three tools. Configure a stdio client with the absolute paths to its Python executable and [server](../../../tools/evidence_mcp.py).

```json
{
  "mcpServers": {
    "archaeology": {
      "command": "/absolute/path/to/venv/bin/python",
      "args": ["/absolute/path/to/indusLongRunningWorkflow/tools/evidence_mcp.py"]
    }
  }
}
```

This local service verifies the snapshot checksum, returns the export hash, accepts no SQL and uses no credentials or network listener. Refresh the checkout to see a later verified release. It exposes three tools. It cannot write to Neon or search outside Study 151.

* `coverage(region="Syria", domain="weights", status="reported")` lists matching development profiles. Up to 30 per page. Omit arguments for the entire frame and advance `offset`.
* `evaluation(hypothesis="administration", site_id="N5701")` returns the hypothesis, result, competing explanation and reviewed IDs. Compare with `commerce`.
* `evidence(record_id="b10")` returns the cylinder claim and citations. Follow `connections` to `b11` and `b12`. Try `evidence(comparison="disagreement")`, `evidence(phase="Palace G", scope="room")` or `evidence(writing_access="reported_content", trace="object_or_sample")`. Retrieve five records at a time. Other exact filters include `site_id`, `region`, `tradition`, `basis`, `role` and `domain`. Free-text `search` also checks source titles. The display summaries are in English. The titles and older graph glosses preserve the original scripts.

`writing_access` concerns what one record supplies. `reported_content` marks an attributed name or text subject, `form_or_number_only` a graphic or numerical description, `context_only` a reference to writing without a usable reading, and `unassessed` no coding. `trace` describes locator precision, from `summary` through `named_unit` to `object_or_sample`. Neither field certifies accuracy. `basis` describes the type of source used. For example, an abstract is inadequate for deciding findspot integrity. A broad period or cultural label never links people to a particular object by itself.

## Query Neon

Follow the argument connecting the cylinder to the suggested official, including access to the original reference. Restrict to the detailed relationship and its direction.

```sql
SELECT i.id, i.properties->>'statement' AS interpretation,
       o.id AS witness, o.properties->>'statement' AS reported,
       o.properties->>'limit' AS caveat, s.id AS citation,
       s.properties->>'publication' AS publication,
       s.properties->>'location' AS locator, s.properties->>'url' AS url
FROM kg.nodes i
JOIN kg.edges p ON p.src=i.id AND p.kind='interprets_observation'
JOIN kg.nodes o ON o.id=p.dst AND o.kind='context_observation'
JOIN kg.edges c ON c.src=o.id AND c.kind='cites'
JOIN kg.nodes s ON s.id=c.dst
WHERE i.id='kg:evidence:151:b12' AND i.kind='interpretation'
ORDER BY o.id,s.id;
```

Retrieve both broad matches and the administrative evidence outside that screen.

```sql
SELECT h.id AS hypothesis, r.properties->>'site_id' AS site_id,
       r.properties->'screen'->>'site_lead' AS broad,
       r.properties->'screen'->>'phase_lead' AS phased,
       r.properties->'screen'->>'shared_unit' AS shared_unit,
       r.properties->>'outcome' AS outcome, r.properties->>'alternative' AS rival
FROM kg.nodes h JOIN kg.edges e ON e.src=h.id AND e.kind='tested_by'
JOIN kg.nodes r ON r.id=e.dst AND r.kind='test_result'
WHERE h.id LIKE 'kg:hypothesis:151:%'
  AND (r.properties->'screen'->>'site_lead'='1' OR r.properties->>'outcome'<>'unresolved')
ORDER BY h.id,site_id;
```

## Reproduction

Run from the repository root. The derived CSV check reads the frozen inputs. No model download is needed for scoring.

```sh
(cd docs/studies/151-evidence && sha256sum -c pilot.sha256)
python3 tools/comparative_evidence.py
python3 tools/evidence_benchmark.py
python3 tools/position_audit.py
python3 -m unittest discover -s tools -p test_comparative_evidence.py
```

To repeat inference use NumPy 2.3.5 and the [pinned Qwen scorer](../../../tools/qwen_pilot.py). These commands each fetch and verify approximately 988 MB of public weights into RAM. They require unused output paths. The model is [Qwen2.5-0.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct/tree/7ae557604adf67be50417f59c2c2f167def9a775), revision `7ae557604adf67be50417f59c2c2f167def9a775`. This is a custom float32 implementation of the 24-layer forward pass with an ASCII-only tokenizer subset and tied output embeddings. Only the four permitted next-token logits are computed. A capital-city smoke check passed. Numerical parity with the reference implementation has not been independently validated.

```sh
OPENBLAS_NUM_THREADS=2 python3 tools/evidence_benchmark.py --run /tmp/new-pilot.csv
OPENBLAS_NUM_THREADS=2 python3 tools/position_audit.py --run /tmp/new-rotation.csv
```

Compare record orders, body hashes, answer and citation columns. Time is machine-specific. Body hashes cover the user message and the fixed system template lives in the hashed scorer. All stimuli in the model trial were ASCII English paraphrases. The initial hashes include both prediction scripts used for the initial trial. The separate rotation was designed after seeing the initial scores.

For development only, `python3 tools/comparative_evidence.py --derive` regenerates the derived tables from the stored run logs. Treat changes as proposals until checked against production. [Graph publication procedure](../../../graph/postgres.md).
