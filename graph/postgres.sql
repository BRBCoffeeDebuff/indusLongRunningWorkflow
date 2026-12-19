-- New schema only. One statement per block for SQL clients with statement limits.
CREATE SCHEMA kg;

CREATE TABLE kg.nodes (
    source_row integer UNIQUE NOT NULL,
    id text PRIMARY KEY,
    kind text NOT NULL,
    properties json NOT NULL
);

CREATE TABLE kg.edges (
    source_row integer PRIMARY KEY,
    src text NOT NULL REFERENCES kg.nodes(id),
    dst text NOT NULL REFERENCES kg.nodes(id),
    kind text NOT NULL,
    properties json NOT NULL
);

-- One historical catalogue entry has a blank ID. Keep that sentinel intact.
CREATE TABLE kg.catalog (
    source_row integer UNIQUE NOT NULL,
    id text PRIMARY KEY,
    alias text NOT NULL,
    carrier text NOT NULL,
    reason text NOT NULL,
    legacy integer NOT NULL,
    ordered text,
    template text NOT NULL
);

CREATE TABLE kg.occurrence (
    source_row integer UNIQUE NOT NULL,
    record text REFERENCES kg.catalog(id),
    raw_pos integer NOT NULL,
    sign text NOT NULL,
    ordered_pos integer,
    PRIMARY KEY (record, raw_pos)
);

CREATE TABLE kg.anchors (
    source_row integer PRIMARY KEY,
    record text NOT NULL REFERENCES kg.catalog(id),
    alias text NOT NULL,
    face text NOT NULL,
    source text NOT NULL,
    status text NOT NULL,
    observation text NOT NULL
);

CREATE TABLE kg.source (
    source_row integer PRIMARY KEY,
    sha256 text NOT NULL,
    revision text NOT NULL,
    python text NOT NULL
);

CREATE TABLE kg.manifest (
    table_name text PRIMARY KEY,
    sqlite_sha256 text NOT NULL,
    row_count bigint NOT NULL,
    rows_sha256 text NOT NULL,
    loaded_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX nodes_kind ON kg.nodes (kind);

CREATE INDEX edges_src_kind ON kg.edges (src, kind);

CREATE INDEX edges_dst_kind ON kg.edges (dst, kind);

CREATE INDEX edges_kind ON kg.edges (kind);

CREATE VIEW kg.neighbors AS
    SELECT src AS node_id, dst AS neighbor_id, 'out' AS direction, kind, properties, source_row
    FROM kg.edges
    UNION ALL
    SELECT dst, src, 'in', kind, properties, source_row
    FROM kg.edges WHERE src <> dst;
