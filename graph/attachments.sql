-- Private metadata only. File content stays in the branch's private uploads bucket.
CREATE TABLE kg.attachments (
    node_id text NOT NULL REFERENCES kg.nodes(id) ON DELETE RESTRICT,
    bucket text NOT NULL DEFAULT 'uploads' CHECK (bucket = 'uploads'),
    sha256 text NOT NULL CHECK (sha256 ~ '^[0-9a-f]{64}$'),
    object_key text GENERATED ALWAYS AS ('evidence/sha256/' || sha256) STORED,
    media_type text NOT NULL CHECK (media_type ~ '^[a-z]+/[a-zA-Z0-9.+-]+$'),
    byte_count bigint NOT NULL CHECK (byte_count > 0),
    citation text NOT NULL CHECK (length(btrim(citation)) > 0),
    rights_note text NOT NULL CHECK (length(btrim(rights_note)) > 0),
    linked_at timestamptz NOT NULL DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (node_id, sha256)
);
