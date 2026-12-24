# STUDYVERSE AI — Question Bank & PYQ System Specification

**Version:** 0.1 (Part 6 — Pre-Implementation Specification)  
**Last Updated:** 2026-12-22  
**Status:** Specification complete — **no code written and no question database populated yet.**

---

## 1. Objective & 3 Strict Primary Categories
Scalable, database-driven Question Bank supporting PYQs, teacher-verified important questions, AI-generated practice questions, topic/chapter/subject/full-exam sets, daily practice, revision, difficult, and concept-based questions.

| Category | Rules & Mandatory Metadata |
|---|---|
| **A. Previous Year Questions (PYQ)** | Genuine past-exam questions storing exam name, conducting authority, year, paper, shift, stage, subject, chapter, topic, question number, text, options, verified answer, explanation, source, and verification status. **Never** invent years/shifts/papers/sources; mark incomplete metadata clearly. |
| **B. Teacher-Verified Important Questions** | Selected/authored by qualified subject experts; require approval before publication. Stores creator, expert reviewer, difficulty, explanation, syllabus mapping, verification status, publication date. |
| **C. AI-Generated Practice Questions** | Generated for target exam/subject/chapter/topic/difficulty/language/level. Always badged **`"AI-Generated Practice Question"`**. **Never** presented as real PYQs or guaranteed questions. |

## 2. 15 Supported Question Types
1. MCQ · 2. Multiple Select · 3. True/False · 4. Fill in the Blanks · 5. Match the Following · 6. One Word · 7. Short Answer · 8. Long Answer · 9. Numerical (tolerance + units) · 10. Mathematical · 11. Diagram-Based · 12. Assertion & Reason · 13. Passage-Based · 14. Case-Based · 15. Image-Based.

Each type defines its own structured answer format and server-side validation rules. For questions lacking a verified answer key, clearly show **"Awaiting verification"** — never invent an official answer.

## 3. Search, Filters & Question Details Screen
- **Paginated, indexed search** across question text, exam, year, subject, chapter, topic, difficulty (`Easy`/`Medium`/`Hard`/`Advanced`), category, language, and type.
- **Quick filters:** Latest, Oldest, Easy/Medium/Hard, PYQ only, Teacher-verified only, AI practice only, Unattempted, Incorrectly answered, Bookmarked. Never loads the entire DB into the frontend.
- **Question Details Screen (16 items):** Category badge, exam name, verified year, subject, chapter, topic, difficulty, statement, options, submission control, correct answer (post-submission), detailed explanation, source info (separate from AI explanation for PYQs), bookmark, report button, and related questions.

## 4. Verification Workflow, Syllabus Versioning & Duplicate Detection
- **8-State Workflow:** `DRAFT` → `AI_CHECKED` → `PENDING_EXPERT_REVIEW` → `VERIFIED` → `PUBLISHED` (+ `REJECTED`, `ARCHIVED`, `UNDER_CORRECTION`). AI approval alone **never** promotes a question to official PYQ status.
- **Syllabus Mapping:** Maps to `Exam` + immutable `SyllabusVersion` + `Subject` + `Chapter` + `Topic` (+ optional `Subtopic`). Supports multiple topic mappings when genuine; keeps historical mappings intact.
- **Duplicate Detection:** Exact, normalized, similarity, and embedding-based matching. Notifies content managers with potential matches for manual merge/reject while preserving distinct legitimate exam sources.

## 5. AI Question Generation, Collections & Recommendations
- **AI Generation:** Authorised admins/teachers specify exam, subject, chapter, topic, type, difficulty, count, language, explanation flag → retrieve verified syllabus → generate → validate structure & answer → duplicate-check → flag uncertain → route to review → publish per policy.
- **Important Collections:** Most Important, Chapter Important, Exam Revision, Frequently Tested Concepts, High-Priority Topics, Beginner/Advanced Practice. **Prohibited:** misleading claims like *"100% Guaranteed Questions"*.
- **Recommendations & Performance Link:** Tracks attempts, correct/incorrect/unanswered, subject/topic/difficulty accuracy, time spent, repeated mistakes. Explains *why* a question is recommended and avoids needless repeats. Never claims practice accuracy equals a guaranteed exam score.

## 6. Reporting, Admin Management & Bulk Import
- **Student Reporting:** Wrong answer, incorrect explanation, typo, duplicate, wrong syllabus mapping, unclear text, incorrect PYQ source, other. Never auto-deletes from a single report.
- **Admin Dashboard:** Create/edit/archive (RBAC-scoped), bulk import/export, verification queue, source/licence management, duplicate review, answer-key & explanation editing, topic mapping, publication scheduling, report handling, version history, full audit logging.
- **Bulk Import (CSV / XLSX / JSON / Templates):** Upload → validate format & columns → check required fields → duplicate detection → validate exam/topic mappings → preview → row-level errors → fix → import valid records → save import report. Never silently skip errors or auto-publish unverified PYQs.

## 7. Content Source & Copyright Management
Tracks source name, URL, publisher/authority, publication date, exam year, permission/licence status, attribution requirement, reviewer, and verification date. Uses **only** legally obtained, licensed, or otherwise permitted content — publicly accessible does not imply free to reproduce.

## 8. Database Models (18) & Performance
`Question`, `QuestionOption`, `QuestionAnswer`, `QuestionExplanation`, `QuestionType`, `QuestionCategory`, `QuestionSource`, `QuestionSourcePermission`, `QuestionReview`, `QuestionVersion`, `QuestionTopicMapping`, `QuestionReport`, `QuestionAttempt`, `QuestionBookmark`, `QuestionNote`, `QuestionImportJob`, `QuestionCollection`, `QuestionCollectionItem` (detailed in `DATABASE_SCHEMA.md`). Optimised via composite indexes, pagination, safe caching, background import & duplicate-detection jobs.


---

# PART 12 EXTENSIONS — EXPANDED QUESTION BANK, PYQ MANAGEMENT & SMART PRACTICE (Sections 1–31)

**Version:** 0.2 — Added 2026-12-22 (Preserves every Part 6 requirement)

## 9. Expanded Content Categories (5 Total)
Builds on Part 6's 3 categories with:
- **D. Teacher-Created Practice Questions** — Independently authored by authorised teachers.
- **E. Personal Student Questions** — Created/saved privately by individual students.

## 10. Expanded Question Types (16) & Rich Content
Adds **Reading Comprehension**, **Formula-Based**, and **Coding/Programming** (16 total including MCQ single/multi, T/F, Fill Blanks, Numerical, Match, Assertion-Reason, Passage, Short, Long, Descriptive, Diagram, Image).
- Rich content supports text, math formulas, scientific symbols, images, diagrams, tables, passages, charts, audio, sub-questions, and instructions with **strict XSS-safe rendering**.

## 11. 8 Smart Practice Modes & Interface
`Topic` · `Chapter` · `Subject` · `PYQ` · `Mixed` · `Weak Topic` · `Timed` · `Daily Challenge`.
- Saves progress across long sessions & temporary network drops.
- Delayed-feedback modes never reveal answers prematurely.
- Descriptive answers integrate directly with Part 9 **AI Answer Checker**.

## 12. Mistake Notebook & Private Personal Collections
- **Mistake Notebook (`MistakeRecord`):** Auto-logs eligible wrong answers from practice & mock tests; supports review, retry, personal notes, Ask AI Teacher, add to revision, mark understood (never auto-marked just by opening explanation).
- **Personal Collections:** Private student-organized sets (subject/topic); duplicate-bookmark prevention.

## 13. Extended Lifecycle States, Translations & Anonymous Question Analytics
- **States:** `Active`, `Needs Revision`, `Under Review`, `Invalidated`, `Retired`, `Archived`. Corrections create new versions, protect historical test scores, and notify affected students where appropriate.
- **Multilingual Translations (`QuestionTranslation`):** Original wording/language preserved (especially PYQs); separate translated versions with reviewer identity & status.
- **Anonymous Question Analytics (`QuestionAnalytics`):** Total attempts, correct/incorrect/skip %, avg time, report counts (minimum sample guard; flags too easy/hard/ambiguous/wrong keys; never exposes individual answers).

## 14. Student AI Generation, Validation Pipeline & PDF Bulk Import
- Students can request AI-generated practice Qs (quota-limited, clearly badged `"AI-Generated Practice Question"`).
- **Validation Pipeline (`QuestionValidationResult`):** Deterministic + model review checks clarity, language, answer correctness, options, duplicates, math/science accuracy, syllabus relevance, difficulty, unsupported claims, ambiguity. AI alone never certifies official content.
- **PDF Bulk Import:** OCR/document extraction routed through human review; rollback supported where safe; never auto-published.
- **Anti-Scraping & Copyright:** No scraping/republishing protected papers; strict `QuestionLicense` & attribution metadata.

## 15. Additional Extension Models (8 — Extending Part 6's 18)
`MistakeRecord` · `QuestionTranslation` · `QuestionAnalytics` · `QuestionGenerationJob` · `QuestionValidationResult` · `QuestionLicense` *(consolidate with `QuestionSourcePermission`)* · `QuestionExamMapping` · `QuestionSubjectMapping` *(consolidate with `QuestionTopicMapping` where appropriate)*.


---

## 16. Cross-Module Integration (14 Modules — Section 32)
Canonical UUID references across: Authentication · Student Profiles · Exam Catalogue · Syllabus Management · AI Teacher · Exam Intelligence · Mock Test · AI Answer Checker · Study Planner · Revision & Flashcards · Performance Analytics · Notifications · Admin Dashboard · Subscription System.

## 17. Parts 1–12 Final Quality Review
- **Aligned:** Zero contradictions on RBAC, 5-category separation (no AI Qs ever labelled PYQ), PYQ source integrity, copyright/anti-scraping, multilingual preservation, XSS-safe rendering, immutable versioning, and scalability.
- **Schema Consolidation Items Before Migrations (7 total):**
  1. Unify `QuestionCollection`/`Item` (Parts 6, 12) + `ImportantQuestionCollection`/`Item` (Part 7).
  2. Reconcile `StudentTopicPerformance` (Part 7) + `TopicPerformanceSummary` (Part 11).
  3. Unify `QuestionLicense` (Part 12) + `QuestionSourcePermission` (Part 6).
  4. Consolidate `QuestionExamMapping` / `QuestionSubjectMapping` / `QuestionTopicMapping` where appropriate without losing multi-mapping support.
  5. Share `AIProvider`/`AIModelConfiguration` across all AI modules.
  6. Share one private file-storage metadata abstraction.
  7. Share one unified notification preference & delivery service.
- **Unresolved Decisions:** Live SMS/Email/OCR/LLM/STT/TTS/vector/storage/payment providers, web cookie vs. header token auth, deletion grace period, minor/DPDP consent flow, Android offline scope, rank cohort minimum, descriptive confidence calibration, spaced-repetition parameters, aggregation cadences, and exact coding-question execution sandbox policy (if coding Qs require auto-execution vs. rubric review).

---

## Part 27 Cross-Reference — Canonical Question Translations
- One canonical `Question` identity linked to `LocalizedContent` / `QuestionTranslation` across languages; preserves original PYQ source/metadata and protects formulas/units (`EDUCATIONAL_TRANSLATION_QUALITY_POLICY.md`).

---

## Part 28 Cross-Reference — Personalized Question Recommendations
- Feeds exam, syllabus, weak topics, incorrect answers, difficulty preference, and upcoming mock context into Q recs while keeping verified PYQ / teacher-verified / AI-generated labels explicit.
