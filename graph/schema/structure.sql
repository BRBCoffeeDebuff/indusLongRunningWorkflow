-- Add once to a restored kg schema. Schema loader separates statements at blank lines.
CREATE TABLE kg.entity_types (kind text PRIMARY KEY, definition text NOT NULL);

CREATE TABLE kg.relation_types (kind text PRIMARY KEY, definition text NOT NULL);

CREATE TABLE kg.modes (mode text PRIMARY KEY, definition text NOT NULL);

CREATE TABLE kg.node_map (
    detail_kind text PRIMARY KEY,
    kind text NOT NULL REFERENCES kg.entity_types
);

CREATE TABLE kg.link_map (
    detail_kind text NOT NULL,
    src_type text NOT NULL REFERENCES kg.entity_types,
    dst_type text NOT NULL REFERENCES kg.entity_types,
    kind text NOT NULL REFERENCES kg.relation_types,
    mode text NOT NULL REFERENCES kg.modes,
    PRIMARY KEY (detail_kind, src_type, dst_type)
);

CREATE VIEW kg.entities AS
SELECT n.source_row, n.id, m.kind, n.kind AS detail_kind, n.properties
FROM kg.nodes n LEFT JOIN kg.node_map m ON m.detail_kind = n.kind;

CREATE VIEW kg.relations AS
SELECT e.source_row, e.src, e.dst, s.kind AS src_type, d.kind AS dst_type,
       m.kind, m.mode, e.kind AS detail_kind, e.properties
FROM kg.edges e
JOIN kg.entities s ON s.id = e.src
JOIN kg.entities d ON d.id = e.dst
LEFT JOIN kg.link_map m ON (e.kind,s.kind,d.kind) = (m.detail_kind,m.src_type,m.dst_type);

CREATE VIEW kg.connections AS
SELECT r.source_row, v.id, v.direction, v.neighbor_id, r.kind, r.mode, r.detail_kind, r.properties
FROM kg.relations r CROSS JOIN LATERAL
  (VALUES (r.src,'out',r.dst), (r.dst,'in',r.src)) v(id,direction,neighbor_id);

CREATE VIEW kg.unmapped_types AS
SELECT 'node' AS object_type, detail_kind, NULL::text AS src_type, NULL::text AS dst_type, count(*) AS affected
FROM kg.entities WHERE kind IS NULL GROUP BY detail_kind
UNION ALL
SELECT 'edge', detail_kind, src_type, dst_type, count(*)
FROM kg.relations WHERE kind IS NULL GROUP BY detail_kind, src_type, dst_type;

CREATE VIEW kg.context_evidence AS
SELECT c.id AS case_id, c.properties->>'site' AS site, c.properties->>'region' AS region,
       c.properties->>'community' AS community, c.properties->>'period' AS case_period,
       c.properties->>'setting' AS setting, c.properties->>'limit' AS case_limit,
       o.id AS observation_id, o.properties->>'basis' AS basis, o.properties->>'scope' AS scope,
       o.properties->>'time_link' AS time_link, o.properties->>'finding' AS finding,
       o.properties->>'limit' AS qualification, o.properties->'glosses' AS glosses,
       u.id AS unit_id, u.properties->>'title' AS unit_title, u.properties->>'function' AS unit_function,
       w.id AS document_id, w.properties->>'title' AS witness, w.properties->>'writing' AS writing,
       w.properties->>'medium' AS medium, w.properties->>'association' AS association,
       ARRAY(SELECT t.dst FROM kg.edges t WHERE t.src=o.id AND t.kind='indexed_topic' ORDER BY t.dst) AS topics,
       ARRAY(SELECT t.dst FROM kg.edges t WHERE t.src=o.id AND t.kind='cites' ORDER BY t.dst) AS source_ids
FROM kg.nodes o
JOIN kg.edges e ON e.dst=o.id AND e.kind='case_observation'
JOIN kg.nodes c ON e.src=c.id AND c.kind='archaeological_case'
LEFT JOIN kg.edges l ON l.src=o.id AND l.kind='observation_unit'
LEFT JOIN kg.nodes u ON u.id=l.dst
LEFT JOIN kg.edges a ON a.src=o.id AND a.kind='observation_document'
LEFT JOIN kg.nodes w ON w.id=a.dst
WHERE o.kind='context_observation';

CREATE VIEW kg.context_terms AS
SELECT o.id AS observation_id, s.id AS source_id, s.properties->>'lang' AS lang,
       g->>'expression' AS expression, g->>'english' AS english, g->>'note' AS note,
       s.properties->>'publication' AS publication, s.properties->>'url' AS url
FROM kg.nodes o CROSS JOIN LATERAL json_array_elements(o.properties->'glosses') g
JOIN kg.edges e ON e.src=o.id AND e.kind='cites'
JOIN kg.nodes s ON s.id=e.dst AND s.properties->>'id'=g->>'source'
WHERE o.kind='context_observation';
