# STUDYVERSE AI — Translation Architecture & Cost Controls

**Version:** 0.1 (Part 27 — Pre-Architecture Blueprint) · **Last Updated:** 2026-12-22

---

- **Workflow:** `Draft` → `Machine Translated` → `Human Review` → `Approved` → `Published` (earlier approved versions preserved).
- **Cost & Performance:** Translation caching, reusable translation memory, batch async jobs (Celery), provider adapters, rate limits, cost tracking, retries, safe fallback language. Never repeatedly re-translate unchanged text.
- **Privacy:** Zero transmission of private student chats or personal docs to external translation APIs without legal basis & consent.
