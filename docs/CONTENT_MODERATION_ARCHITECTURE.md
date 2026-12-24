# STUDYVERSE AI — Content Moderation Architecture

**Version:** 0.1 (Part 25 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22

---

## Hybrid Pipeline
- **Layers:** Rule-based checks + ML classifiers + contextual AI analysis + URL reputation (where available) + human review queues.
- **Structured Output:** `category`, `severity`, `confidence`, `explanation`, `recommended_action`, `review_required`. Internal bypass-sensitive rules never exposed.
- **Async & Cost-Controlled:** Priority Celery queues, dedupe, caching where safe, risk-based model routing; normal low-risk learning interactions are not blocked waiting on expensive AI checks.
