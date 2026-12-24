# STUDYVERSE AI — Search Ranking & Relevance Strategy

**Version:** 0.1 (Part 19 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22

---

## Hybrid Scoring Signals
1. Exact query match & partial/fuzzy match (keyword + trigram).
2. Semantic similarity (`pgvector` cosine score for paraphrase/cross-language queries).
3. Subject & topic relevance + detected search intent.
4. Selected examination & student language preference.
5. Content verification status (verified PYQs/teacher-verified clearly distinguished from AI-generated practice).
6. Content freshness (critical for Current Affairs & updated syllabus versions).
7. Authorized content availability & transparent learning-goal alignment.

## Governance Rules
- Never rank solely by popularity.
- Never allow ranking weight tweaks to misrepresent unverified or AI-generated content as verified/official.
- Provide concise recommendation reasons when helpful (e.g., matching exam/topic/weak area).
- Never invent or hallucinate search results when retrieval returns zero matches.
