-- Study 155. Two read-only queries on kg in indus_kg.
-- Legacy aggregate replication only. This is the earlier 371-document collection.
WITH econ AS (
  SELECT id, split_part(id,':',2) AS pid,
         ARRAY(SELECT t->>'form' FROM jsonb_array_elements(properties::jsonb->'tokens') t) AS forms,
         EXISTS (SELECT FROM jsonb_array_elements(properties::jsonb->'tokens') t
                 WHERE (t->'roles') ? 'NUMBER') AS numbered
  FROM kg.nodes WHERE kind='sumerian_economic_line'
), legends AS (
  SELECT regexp_split_to_array(properties->>'title','[- /]+') parts
  FROM kg.nodes WHERE kind='sumerian_legend'
)
SELECT word, count(*) AS lines, count(DISTINCT pid) AS documents,
       count(*) FILTER (WHERE numbered) AS numbered,
       (SELECT count(*) FROM legends WHERE word=ANY(parts)) AS legend_components
FROM econ
JOIN unnest(ARRAY['*','ku6','ab2','udu','gu4','sze','i7','e2','a-sza3','ki']) w(word)
  ON (word='*' OR word=ANY(forms))
GROUP BY word ORDER BY word;

-- The catalogue template is already canonical up to reversal.
WITH codes AS (
 SELECT ARRAY(SELECT split_part(src,':',2) FROM kg.edges
   WHERE kind='assigned_visual_family' AND dst='pictographic_family:fish') AS fish,
   ARRAY(SELECT properties->>'sign' FROM kg.nodes WHERE kind='conceptual_lexeme'
   AND properties->>'symbolic_label' LIKE 'STROKE.%') AS marks
), designs AS (
 SELECT DISTINCT e.dst site, c.carrier, string_to_array(c.template,' ') seq
 FROM kg.catalog c JOIN kg.edges e ON e.src='artifact_record:'||c.id AND e.kind='site'
 WHERE c.carrier IN ('SEAL','TAB') AND c.reason='clean'
   AND e.dst IN ('site:Harappa','site:Mohenjo-daro','site:Lothal')
), cells AS (
 SELECT site, carrier, cardinality(seq) len, count(*) n,
        count(*) FILTER (WHERE seq && fish) f,
        count(*) FILTER (WHERE seq && marks) b,
        count(*) FILTER (WHERE seq && fish AND seq && marks) both_present
 FROM designs CROSS JOIN codes GROUP BY site, carrier, cardinality(seq)
)
SELECT carrier, sum(n) designs, sum(f) fish, sum(b) marked, sum(both_present) observed,
       round(sum(f*b::numeric/n),3) length_expected
FROM cells GROUP BY carrier ORDER BY carrier;
