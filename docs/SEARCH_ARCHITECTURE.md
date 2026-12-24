# STUDYVERSE AI — Search Architecture (Hybrid Retrieval)

**Version:** 0.1 (Part 19 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22

---

## 1. Cost-Efficient Hybrid Retrieval Stack
- **Primary Store:** PostgreSQL Full-Text Search (keyword/lexical + trigram/fuzzy for transliteration & typos) + **`pgvector`** (semantic embeddings for cross-language & paraphrase retrieval).
- **Caching:** Redis for permission-scoped suggestions/query caching & rate limiting (never cross-leaking private user results).
- **Async Indexing:** Celery background workers triggered on publish/edit/delete/retire/correction events across source modules.
- **Future Portability:** Repository/service adapter interface isolates search queries so migration to a dedicated engine (e.g., OpenSearch/Meilisearch) is possible later only when real scale justifies it.

## 2. Retrieval Pipeline
1. Validate & sanitize query (Unicode normalization, language detection, length/rate limits).
2. Check user identity, role, exam context, subscription tier, and module permissions.
3. Run hybrid retrieval: lexical FTS + `pgvector` semantic similarity (where enabled) + strict metadata/ACL pre-filters.
4. Fuse & re-rank (`SEARCH_RANKING_STRATEGY.md`), attach verified/AI-generated/access badges.
5. Strip unauthorized fields, build safe highlighted snippets, log privacy-safe aggregated analytics, return paginated results.
