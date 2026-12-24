# STUDYVERSE AI — Cross-Module Integration Specification

**Version:** 0.1 (Part 29) · **Last Updated:** 2026-12-22

---

- **Shared `ai_core` Layer:** Unifies AI Teacher, Q Gen, Important Q Intelligence, Answer Checker, Current Affairs Summaries, Support Assistant, Moderation, Personalization, Adaptive Learning, and Recommendation Explanations — shared provider adapters, prompt registry, timeouts, retries, fallbacks, cost tracker. Private conversation context **never** crosses modules without explicit purpose & permission.
- **Canonical Question Versioning:** One `Question` identity, immutable snapshots inside historical mock-test attempts (later edits never rewrite past scores).
- **Content & Provenance:** One `Draft`→`AI Checked`→`Pending Review`→`Verified`→`Published` workflow feeds Search (Part 19) & Recommendations (Part 28).
- **Role Isolation:** Student, Parent (consent-gated), Teacher (class-scoped), Affiliate (no student PII), and 12 Admin RBAC roles enforced backend-wide.
- **Offline Boundary:** Server-authoritative data (payments, subscriptions, official mock exam submissions, auth) **never** trusts unverified offline edits.
