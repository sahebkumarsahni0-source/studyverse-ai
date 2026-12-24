# STUDYVERSE AI — Exam Intelligence, Analysis & Topic Priority Specification

**Version:** 0.1 (Part 7 — Pre-Implementation Specification)  
**Last Updated:** 2026-12-22  
**Status:** Specification complete — **no code written and no examination data collected or verified yet.**

---

## 1. Objective & Core Principles
Combines verified historical examination analysis, official syllabus metadata, question-bank coverage, and individual student performance to guide preparation priorities.

**Non-Negotiable Safety & Accuracy Rules:**
- **Never** invent PYQs, counts, trends, or statistics.
- If only 2–3 years of verified papers exist, never claim 10 years were analysed; never treat missing papers as zero-question papers.
- **Never** display *"Guaranteed question"*, *"100% sure question"*, *"Confirmed upcoming question"*, or *"Leaked paper question"*.
- Clearly state that historical patterns cannot guarantee future exam questions and must not cause students to ignore remaining syllabus topics.

## 2. Dashboard & Analysis Views
- **Intelligence Dashboard (15 fields):** Selected exam, cycle/year, syllabus version, subject, chapter, topic, historical frequency, available PYQ coverage, topic priority, difficulty distribution, student accuracy, weak topics, recommended revision topics, recommended practice Qs, analysis update date. Filters: exam, subject, chapter, topic, year range, difficulty, language.
- **Chapter-Wise Analysis:** Name, syllabus coverage, total PYQs, historical frequency, important topics, priority, difficulty distribution, student performance, recommended Qs & revision.
- **Topic-Wise Analysis:** Intro, syllabus mapping, historical frequency, PYQs, teacher-verified Qs, AI practice Qs, difficulty, student accuracy, common mistakes, revision, related topics, direct **Ask AI Teacher** launch with full exam/topic context.
- **Year Comparison:** Side-by-side comparison across available years (frequency, subject/difficulty/type distributions, coverage) explicitly marking incomplete years.
- **Visual Analytics:** Accessible mobile-friendly charts showing data ranges, handling missing data without misleading scales, and providing textual summaries.

## 3. Transparent Frequency Calculation (3 Distinct Metrics)
Never conflate these three separate measurements:
1. **Total mapped questions** in a topic.
2. **Number of verified papers** containing the topic.
3. **Number of examination years** represented.

Also computes frequency per available paper, per available year, recent historical frequency, and long-term historical frequency — all documented in admin methodology docs.

## 4. Dual Topic Priority Scoring (Never Merged Into One Opaque Number)
- **Exam-Oriented Priority (Shared):** Historical frequency, recent frequency, official syllabus importance (where evidenced), coverage, difficulty.
- **Personal Learning Priority (Private per Student):** Student accuracy, incorrect answers, unattempted Qs, repeated mistakes, time spent, revision history, practice frequency.
- **Labels (Always with Reason):** `Very High Priority`, `High Priority`, `Medium Priority`, `Normal Priority`, `Needs Personal Revision`.
- **Governance:** Admin-configurable weights, versioned methodology (`TopicPriorityMethodology`), full audit trail.

## 5. Data Coverage & Evidence Confidence Indicator
Every analysis displays: verified papers available, years covered, mapped questions count, % mapped to syllabus (where measurable), missing data notes, data freshness, and methodology version.
- Example (sparse): *"Limited evidence: Only two verified papers are available for this examination."*
- Example (insufficient): *"Not enough verified data for reliable historical analysis."*

## 6. AI Important Question Generation & Grounded Explanations
- Follows the 13-step RAG-grounded pipeline using exam, syllabus version, verified material, PYQs, and student level; badged **`"AI-Generated Practice Question"`**; never labelled as PYQ.
- Students can ask *"Why is this topic high priority?"*, *"What should I study first?"*, etc. — AI answers strictly from real analysis records, distinguishing **historical evidence**, **AI interpretation**, and **personal recommendations**.

## 7. Exam Pattern Analysis, Updates & Performance Architecture
- Clearly separates **official examination patterns** from **patterns inferred from historical papers**.
- **Update Workflow:** New verified Qs published → identify affected exams/versions → background incremental recalculation → save new `AnalysisVersion` (preserving history) → swap live only after completion (never serve partial updates).
- Shared exam statistics are cached separately from private student performance/priority calculations.

## 8. Cross-Module Integration & Data Ownership Map

| Module | Single-Source Ownership | Consumes From |
|---|---|---|
| Exam Catalogue & Syllabus | Exams, versions, patterns, subjects, chapters, topics | Admin |
| Question Bank & PYQ | Questions, options, answers, verified sources, attempts | Exam Catalogue |
| **Exam Intelligence (Part 7)** | Frequencies, trends, priority methodology, exam/personal priority scores, analysis versions | Exam Catalogue, PYQ, Question Bank, Student Performance |
| AI Teacher | Conversations, RAG retrieval, grounded explanations | Syllabus, Question Bank, Exam Intelligence |
| Mock Test (Part 8) | Test templates, attempts, scores, timing | Exam Catalogue, Question Bank |
| Study Planner & Revision | Daily schedule, revision queue | Student Profile, Exam Intelligence, Mock Test |
| Admin & Analytics | Configurations, audit logs, dashboards | All modules (RBAC-scoped) |

*Schema Consolidation Note:* Part 6's `QuestionCollection`/`QuestionCollectionItem` and Part 7's `ImportantQuestionCollection`/`ImportantQuestionCollectionItem` should be consolidated into **one canonical collection model pair** during final architecture review to avoid duplicate tables.
