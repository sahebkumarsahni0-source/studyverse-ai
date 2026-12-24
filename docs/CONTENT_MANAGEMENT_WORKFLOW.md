# STUDYVERSE AI — Content Management & Publishing Workflow

**Version:** 0.1 (Part 18 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22

---

## 1. Central Lifecycle State Machine
`Draft` → `AI Checked` → `Pending Review` → `Verified` → `Published`

Side/terminal states: `Needs Revision`, `Rejected`, `Archived`, `Removed`.

## 2. Covered Content Types
Questions, Answer Keys, Explanations, Current Affairs, Notes & Study Resources, Courses, Videos, Teacher Materials, Exam/Syllabus Versions.

## 3. Mandatory Governance Rules
1. **Human Review Gate:** AI checks assist QA (duplicate, formatting, profanity, citation presence) but **never** auto-promote content to `Verified`.
2. **PYQ Provenance:** Never label AI-generated questions as actual PYQs; preserve exam year, paper, shift, and official source reference.
3. **Version History:** Publishing a new syllabus or corrected item preserves historical versions instead of overwriting live history used by past tests/analytics.
4. **Current Affairs Corrections:** Retractions/corrections leave visible timestamps, editor identity, and source attribution.
5. **Bulk Import Safety:** CSV/XLSX imports enter as `Draft` / `Pending Review` (validated preview required); bulk import can never bypass verification.
6. **Auditability:** Every transition logs `reviewer_id`, `from_state`, `to_state`, `reason`, `content_version`, and `timestamp` in `ContentReview` + `AdminAuditLog`.
