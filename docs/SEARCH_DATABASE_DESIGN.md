# STUDYVERSE AI — Search Database Design

**Version:** 0.1 (Part 19 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22  
**Target Engine:** PostgreSQL + `pgvector` (UTF-8 end-to-end).

---

## 10 Planned Entities (Canonical #279–#288)
*(Reuses source module tables via `source_module` + `source_content_id`; avoids duplicating entire private documents.)*

279. `search_documents` (`SearchDocument`) — `source_module`, `source_content_id`, `title`, `searchable_text`, `language`, `metadata_json`, `visibility`, `publication_status`, `verification_status`, `syllabus_version`, `index_version`, `updated_at`.
280. `search_index_records` (`SearchIndexRecord`) — FTS `tsvector`, `pgvector` embedding vector (when enabled), index status, error info.
281. `search_synonyms` (`SearchSynonym`) — Hindi/English/Hinglish synonym & transliteration groups.
282. `search_query_logs` (`SearchQueryLog`) — privacy-safe query analytics (hashed/anonymized where appropriate, result count, latency, zero-result flag).
283. `search_click_events` (`SearchClickEvent`) — result position, category, click-through tracking (aggregated).
284. `recent_searches` (`RecentSearch`) — private per-user history, auto-retention expiry, clear/disable flag.
285. `saved_searches` (`SavedSearch`) — user-saved query, label, filters JSON.
286. `search_alerts` (`SearchAlert`) — linked `SavedSearch`, paused state, last notified timestamp.
287. `search_index_jobs` (`SearchIndexJob`) — async rebuild/update/delete job tracking & error logs.
288. `search_configurations` (`SearchConfiguration`) — configurable ranking weights, enabled categories, timeouts, limits.
