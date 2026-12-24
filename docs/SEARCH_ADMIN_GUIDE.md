# STUDYVERSE AI — Search Admin Management Guide

**Version:** 0.1 (Part 19 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22

---

## Authorized Admin Controls (`/api/v1/admin/search/`)
- View aggregated search analytics (popular queries, latency, CTR, zero-result queries to spot content gaps — never browsing individual students' private search histories).
- Manage searchable categories and disable problematic search sources safely.
- Manage Hindi/English/Hinglish synonym & transliteration dictionaries (`SearchSynonym`).
- Configure ranking weights (`SearchConfiguration`) with full audit trail; cannot misrepresent unverified/AI-generated items as verified.
- Monitor indexing errors (`SearchIndexJob`) and trigger controlled index rebuilds.
- All config changes require RBAC authorization (`AI Manager` / `Technical Operations Admin` / `Super Admin`) and produce append-only `AdminAuditLog` entries.
