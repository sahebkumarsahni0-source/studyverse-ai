"""Production PostgreSQL + pgvector + FTS DDL reference and migration helpers.

Used during PostgreSQL deployment (when pgvector extension is installed) while
SQLite dev/unit tests run exact cosine similarity over JSON-stored float vectors.
"""
from __future__ import annotations


def get_pgvector_setup_sql(embedding_dim: int = 768) -> str:
    if embedding_dim <= 0 or embedding_dim > 4096:
        raise ValueError("embedding_dim must be between 1 and 4096.")
    return f"""-- STUDYVERSE AI: PostgreSQL + pgvector + Hybrid Search (FTS + Vector) Setup
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- Native pgvector column mirrored beside portable embedding_vector JSON for zero-downtime migration
ALTER TABLE knowledge_base_knowledgeembedding
    ADD COLUMN IF NOT EXISTS embedding vector({embedding_dim});

-- HNSW index for fast approximate cosine similarity search
CREATE INDEX IF NOT EXISTS idx_kb_embedding_hnsw
    ON knowledge_base_knowledgeembedding
    USING hnsw (embedding vector_cosine_ops)
    WITH (m = 16, ef_construction = 64);

-- Bilingual / Simple Full-Text Search vector on chunks for exact keyword matching
ALTER TABLE knowledge_base_knowledgechunk
    ADD COLUMN IF NOT EXISTS search_vector tsvector
    GENERATED ALWAYS AS (
        to_tsvector('simple', coalesce(chunk_text, '') || ' ' || coalesce(search_keywords, ''))
    ) STORED;

CREATE INDEX IF NOT EXISTS idx_kb_chunk_fts
    ON knowledge_base_knowledgechunk
    USING GIN (search_vector);

-- Partial B-Tree indexes enforcing fast exam / class / verification filtering at DB level
CREATE INDEX IF NOT EXISTS idx_kb_item_filter
    ON knowledge_base_knowledgeitem (exam_id, class_or_level, subject_id, verification_status, content_origin, is_active);

CREATE INDEX IF NOT EXISTS idx_kb_item_topic_lang
    ON knowledge_base_knowledgeitem (topic_id, language, is_active);
"""


def get_hybrid_search_sql_reference() -> str:
    return """-- Reference PostgreSQL Hybrid Search (BM25/FTS + pgvector cosine + RRF)
-- Executed with mandatory backend exam_id / class_or_level / subject_id filters.
WITH keyword_hits AS (
    SELECT c.id AS chunk_id,
           ROW_NUMBER() OVER (ORDER BY ts_rank_cd(c.search_vector, plainto_tsquery('simple', %s)) DESC) AS rnk
    FROM knowledge_base_knowledgechunk c
    JOIN knowledge_base_knowledgeitem i ON i.id = c.item_id
    WHERE i.is_active = TRUE
      AND i.exam_id = %s
      AND c.search_vector @@ plainto_tsquery('simple', %s)
    LIMIT 40
),
vector_hits AS (
    SELECT c.id AS chunk_id,
           ROW_NUMBER() OVER (ORDER BY e.embedding <=> %s::vector) AS rnk
    FROM knowledge_base_knowledgeembedding e
    JOIN knowledge_base_knowledgechunk c ON c.id = e.chunk_id
    JOIN knowledge_base_knowledgeitem i ON i.id = c.item_id
    WHERE i.is_active = TRUE
      AND i.exam_id = %s
      AND e.model_registry_id = %s
    ORDER BY e.embedding <=> %s::vector
    LIMIT 40
)
SELECT COALESCE(k.chunk_id, v.chunk_id) AS chunk_id,
       COALESCE(1.0 / (60 + k.rnk), 0) + COALESCE(1.0 / (60 + v.rnk), 0) AS rrf_score
FROM keyword_hits k
FULL OUTER JOIN vector_hits v ON k.chunk_id = v.chunk_id
ORDER BY rrf_score DESC
LIMIT %s;
"""
