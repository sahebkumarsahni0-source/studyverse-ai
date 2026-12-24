# STUDYVERSE AI — Student Performance Analytics & Learning Insights Specification

**Version:** 0.1 (Part 11, Sections 1–32 — Pre-Implementation Specification)  
**Last Updated:** 2026-12-22  
**Status:** Specification complete through Section 32 — **no code written and no analytics computed yet.**

---

## 1. Objective & Core Principles
Transforms real learning activity across all STUDYVERSE AI modules into understandable metrics, weakness diagnosis, readiness estimates, and actionable next steps.
- **Zero fake stats or sample data presented as real student records.**
- **Zero pass/selection/rank guarantees.**
- **Strict separation** between deterministic measured metrics and AI-generated interpretations/estimates.
- **Honest missing-data handling:** Never show `0` when data is simply unavailable for a period.

## 2. Dashboard Sections & Timezone-Aware Filters
- **Overall Progress:** Syllabus %, completed chapters, topics studied/strong/needing revision, questions attempted/correct/incorrect, accuracy %, mock tests attempted, avg/latest mock score, consistency.
- **Exam Preparation:** Active exam, date, days remaining, syllabus completion, subject readiness indicators, trend, attention topics.
- **Quick Insights:** Data-backed observations only.
- **Time Filters (Student Timezone):** `Today`, `Last 7 days`, `Last 30 days`, `Last 90 days`, `Last 6 months`, `All time`, `Custom range`.

## 3. Subject, Chapter, Topic & Mock-Test Analytics
- **Subject / Chapter / Topic:** Attempted, correct, incorrect, unanswered, accuracy, avg time, mock performance, revision history, last studied/revised, trend, status (`Not Started`, `Learning`, `Needs Practice`, `Needs Revision`, `Improving`, `Strong`). Never classifies a topic `Strong` from a single correct answer; enforces minimum evidence & confidence.
- **Exact Formulas:** `Accuracy = (Correct / Attempted) × 100` (zero-attempt safe); distinct from overall score, marks obtained/max, negative/partial marking, cancelled/invalidated Qs, subject weightages. Precision & rounding documented.
- **Mock Test Analytics:** Compare multiple attempts across compatible tests only; explicitly warn when difficulty/pattern/scoring rules differ.
- **Trends:** Daily/weekly/monthly/subject/chapter/accuracy/mock/consistency trends showing attempt count per data point — never inventing artificial trend lines.

## 4. Weakness Detection & Mistake Analysis
- **7 Weakness Categories:** Conceptual, Calculation error, Memory/recall difficulty, Time management, Reading/interpretation, Answer writing, Repeated careless mistakes (labels uncertain causes as *possible* and invites confirmation).
- **Mistake Analysis:** Incorrect, repeated incorrect, skipped, slow questions, wrong formulas, misunderstandings, answer-writing & reasoning mistakes — linked to Review, Explain, **Ask AI Teacher**, Similar Practice, Bookmark, Add to Revision, Mark Understood.

## 5. Insights, Recommendations, Readiness & Confidence
- **Every AI Insight Includes:** Title, explanation, supporting evidence, data period, confidence level, suggested action, related subject/topic, date generated (clearly labelled AI interpretation).
- **Next-Step Recommendations:** Link directly to real modules; explain *why*; support Start, Save for Later, Dismiss, Mark Completed; avoid repetition.
- **Learning Readiness Indicator:** Combines syllabus coverage, topic performance, mocks, revision, accuracy, consistency, recent improvement, and data coverage. Shows individual factors, missing data, confidence, and improvement steps. Never assigns high readiness from syllabus completion alone.
- **Data Confidence Labels (Configurable Thresholds):** `Insufficient Data`, `Low Confidence`, `Moderate Confidence`, `High Confidence`.

## 6. Study Time, Consistency, Revision & Answer-Writing Analytics
- **Study Time:** Planned vs. actual active time, completed sessions, paused time (excluded from active), subject/topic/daily/weekly/monthly breakdown. Duration never treated as proof of understanding.
- **Consistency & Habits:** Active days, completed/missed/rescheduled tasks, weekly regularity. Non-shaming; optional streaks disableable.
- **Revision Effectiveness:** Attempts, recall outcomes, on-time vs. overdue, improvement — framed as *observed revision performance*, never claiming to measure biological memory directly.
- **Answer Writing:** Content relevance, accuracy, completeness, clarity, structure, examples, math steps, presentation. Marks are AI estimates; no comparing incompatible rubrics; surfaces low OCR confidence.
- **Learning Profile:** Measurable educational indicators only — **no** personality or innate-intelligence labels.

## 7. Goals, Comparisons, Reports, Charts & Customization
- **Goals:** Daily/weekly/monthly/exam targets with actual vs. remaining, deadline, status; never modified automatically without approval.
- **Comparisons:** Week-over-week, month-over-month, recent mocks, subject/topic over time using compatible data only (notes sample/difficulty/pattern differences).
- **PDF Reports:** Daily/weekly/monthly/subject/chapter/mock/revision/full-exam reports with preview before export, data limitations, and strict user isolation.
- **Charts:** Responsive, mobile-friendly, WCAG AA contrast, text alternatives, clear units/date ranges, loading/empty/error states — zero decorative fake values.
- **Multi-Exam & Widget Customization:** Separate dashboards per exam + combined overview (never blindly mixing incompatible exam scores). Toggle/reorder widgets, default exam/period/chart views persisted securely.

## 8. Admin, Parent/Teacher Reporting & Hybrid AI Architecture
- **Admin Analytics:** Aggregated, anonymised platform KPIs (RBAC-enforced, audited; never exposes private chats, notes, or records without authorised operational reason).
- **Parent / Teacher Reporting:** Consent-gated progress summaries only — excludes private AI chats, notes, and uploaded answer sheets.
- **Hybrid Analytics Engine (5 Separated Layers):**
  1. Deterministic metric calculations
  2. Statistical trend analysis
  3. Rule-based weakness detection
  4. AI-generated explanations
  5. Personalized recommendations
- **Scalability:** Composite indexes, pagination, background aggregation, caching with safe invalidation, explicit real-time vs. periodic freshness indicators.

## 9. Database Models (16)
`StudentPerformanceSnapshot`, `SubjectPerformanceSummary`, `ChapterPerformanceSummary`, `TopicPerformanceSummary`, `PerformanceMetric`, `PerformanceTrend`, `StudentLearningInsight`, `LearningRecommendation`, `StudentReadinessAssessment`, `ReadinessFactor`, `PerformanceGoal`, `GoalProgress`, `PerformanceReport`, `DashboardPreference`, `AnalyticsEvent`, `AnalyticsAggregationJob` (detailed in `DATABASE_SCHEMA.md`).


---

## 10. Security, Privacy & Error / Empty States (Sections 33–34)
- **Strict Authorization:** Backend-enforced student isolation; private report downloads (no public URLs); consented Parent/Teacher summaries only; analytics APIs **never** expose AI conversation history, private notes, or uploaded documents; rate limits & audit logging.
- **Honest Empty/Error States:** No study activity, no mocks, no completed syllabus, insufficient data, missing exam date, deleted/invalidated Qs, changed marking rules, incompatible tests, AI/aggregation/report failure, permission denied, offline, stale cache — zero fabricated substitute stats.

## 11. Cross-Module Integration & Data Ownership (Section 37 — 17 Modules)
Consistent UUIDs (`user_id`, `exam_profile_id`, `exam_id`, `exam_version_id`, `topic_id`) across: Authentication · Student Profiles · Exam Catalogue · Syllabus · AI Teacher · Question Bank · Exam Intelligence · Mock Test · AI Answer Checker · Study Planner · Revision · Flashcards · Notes · Notifications · Parent & Teacher Accounts · Subscriptions · Admin Dashboard.
Every metric traces back to one canonical source record (zero duplicate conflicting scores).

## 12. Parts 1–11 Final Quality Review (Section 38)
- **Aligned:** Formulas (`Accuracy = Correct / Attempted × 100`, `Decimal` scoring, zero-attempt guards, negative/partial rules), confidence thresholds, readiness disclaimers, multi-exam isolation, private report security, and RBAC stay consistent across Parts 1–11.
- **5 Schema Consolidation Items Before Migrations:**
  1. Unify `QuestionCollection`/`Item` (Part 6) + `ImportantQuestionCollection`/`Item` (Part 7).
  2. Reconcile `StudentTopicPerformance` (Part 7) + `TopicPerformanceSummary` (Part 11) into one canonical summary table.
  3. Share `AIProvider`/`AIModelConfiguration` across all AI modules (Parts 5, 6, 7, 9, 10, 11).
  4. Share one private file-storage metadata abstraction across AI attachments, answer sheets, and generated PDF reports.
  5. Share one unified notification preference & delivery service.
- **Unresolved Technical Decisions:** Live SMS/Email/OCR/LLM/STT/TTS/vector/storage/payment providers, web cookie vs. header token auth, deletion grace period, minor/DPDP consent flow, Android offline scope, rank cohort minimum size, descriptive confidence calibration, spaced-repetition parameters, and real-time vs. scheduled aggregation cadences.

---

## Part 28 Cross-Reference — Analytics Feeding Personalization
- Reuses Part 11 measured strength/weakness snapshots as primary evidence for `StudentLearningSignal` and recommendations (avoids duplicate analytics tables).
