# STUDYVERSE AI — Smart Study Planner, Timetable, Revision & Spaced Repetition Specification

**Version:** 0.1 (Part 10, Sections 1–32 — Pre-Implementation Specification)  
**Last Updated:** 2026-12-22  
**Status:** Specification complete through Section 32 — **no code written yet.**

---

## 1. Objective & Core Rules
AI-powered Smart Study Planner generating realistic, personalized daily/weekly/monthly schedules integrated with AI Teacher, Question Bank, Mock Tests, Answer Checker, and Exam Intelligence.
- **Never** generate overlapping tasks, unrealistic hours, or ignore sleep/school/coaching/work/meals/rest days.
- **Never** silently overwrite a student's manual schedule or claim the full syllabus fits if time is insufficient (explain trade-offs instead).
- Clearly label all **AI-generated recommendations**.

## 2. Dashboard, Availability & Exam Deadlines
- **Dashboard:** Today's plan, completed/pending tasks, remaining study time, upcoming revisions, weekly & syllabus progress, exam date, weak-topic recs, next session, optional streak, overall progress + 7 quick actions.
- **Availability Inputs:** Wake/sleep, school/college, coaching, job, meals, personal activities, weekly holidays, preferred study slots (minimal required fields only).
- **Deadline Handling:** Computes days remaining, workload, revision & mock time, final prep window. Handles unannounced, postponed, rescheduled, passed, and multiple upcoming exam dates cleanly.

## 3. Syllabus Status, Daily/Weekly/Monthly Views & Deterministic Validation
- **Topic Statuses:** `Not Started`, `Learning`, `Completed`, `Needs Revision`, `Mastered` (never auto-marked complete merely by opening).
- **Daily Timetable:** Subject, chapter, topic, task type, start/end, duration, priority, status, breaks — zero overlaps.
- **Weekly Plan (Mon–Sun):** Targets, subject allocation, revisions, mocks, rest/flexible days; manual edits preserved.
- **Monthly Roadmap:** Planned vs. actual targets separately.
- **AI Planning Engine:** Produces structured schedule JSON validated deterministically against student availability and constraints **before** saving.

## 4. Priority, 14 Task Types & Study Session Tracker
- **Priority Labels:** `High Priority`, `Medium Priority`, `Normal Priority` — always explained with reason; never claims historical frequency guarantees exam questions.
- **14 Task Types:** Learn New Topic · Watch/Read Lesson · Practice Qs · Solve PYQs · Revise Topic · Revise Formulas · Attempt Mock Test · Review Mock Mistakes · Answer Writing Practice · Review Answer Checker Feedback · Flashcard Revision · Current Affairs · Complete Chapter · Personal Custom Task.
- **Session Tracker:** Start, Pause, Resume, Complete, Cancel, optional manual record. Tracks active vs. paused time separately (paused never counts as active), server-validated, duplicate-session guard, focused UI with Notes & AI Teacher shortcuts, optional brief post-session feedback.

## 5. Missed Tasks, Adaptive Replanning & Versioning
- **Missed Tasks:** Reschedule, skip, mark not required, move day, backlog, or replace with shorter task — never blindly stacks everything onto tomorrow.
- **Adaptive Replanning:** Shows what changes, affected tasks, and proposed new schedule → student **accepts or rejects**; preserves previous `StudyPlanVersion` and completed records.

## 6. Spaced Repetition, Revision Queue, Flashcards & Mastery
- **Spaced Repetition:** Configurable adaptive intervals (e.g., 1/3/7/14 days illustrative), tuned by recall, mistakes, difficulty, last review, exam date, and available time.
- **Revision Queue:** Due today, overdue, upcoming, high-priority, recently completed.
- **Retrieval Practice & Flashcards:** Personal, lesson-saved, and clearly labelled AI-assisted flashcards (Hindi/English/Hinglish); decks, known/difficult marking, no fabricated sources.
- **Mastery Indicators:** `Not Started`, `Learning`, `Needs Practice`, `Needs Revision`, `Improving`, `Strong` — clearly framed as performance-based learning indicators, not direct biological memory measurement.

## 7. Calendar, Reminders, Progress, Streaks & Well-Being
- **In-App Calendar:** Daily/weekly/monthly views, add/edit/move/delete, filter by subject/type; external calendar optional later.
- **Reminders:** Session, revision, missed, mock, weekly goals, deadlines — respects quiet hours, daily caps, category toggles, and permissions; zero spam repeats.
- **Progress & Streaks:** Planned vs. actual active time + tasks/revisions/practice/mocks. Optional non-shaming streak (can be disabled; never counts inactive time).
- **Workload Balancing:** Breaks, rest days, lighter days, honest trade-off warnings when syllabus exceeds available time.

## 8. Multi-Exam Planning, Notes, Privacy & Offline Design
- **Multi-Exam:** Separate syllabus progress & dates; opt-in combined timetable with overlap detection without blindly merging differently scoped topics.
- **Notes & Privacy:** Private topic/formula/session notes. Parent/Teacher access strictly follows Part 3 consent model (no private AI chats, private notes, or unapproved plan edits; audited).
- **Offline-Aware Design:** Planned caching of plans/notes and queued sync with conflict resolution — **not** claimed fully offline until implemented and tested.

## 9. Database Models (21)
`StudyPlan`, `StudyPlanVersion`, `StudyTask`, `StudyTaskDependency`, `StudySchedule`, `StudySession`, `StudySessionEvent`, `StudyAvailability`, `StudyGoal`, `StudyProgress`, `TopicMasteryRecord`, `RevisionSchedule`, `RevisionAttempt`, `FlashcardDeck`, `Flashcard`, `FlashcardReview`, `StudyCalendarEvent`, `StudyReminder`, `StudyNotificationPreference`, `StudyPlanChange`, `StudyPlanRecommendation` (detailed in `DATABASE_SCHEMA.md`).


---

## 10. Modular AI & Planning Architecture (Section 34)
Eight decoupled services with deterministic scheduling validation (never trusting raw AI JSON for time constraints):
1. `StudyPlanGenerationService`
2. `TimetableSchedulingService` (overlap & availability conflict validator)
3. `TaskPrioritizationService`
4. `RevisionSchedulingService` (spaced repetition engine)
5. `MasteryEstimationService`
6. `WorkloadValidationService` (flags when remaining syllabus exceeds available time)
7. `AdaptiveReplanningService` (diff preview + accept/reject)
8. `RecommendationExplanationService`

Shared provider adapter (`AIProvider`/`AIModelConfiguration`), prompt versioning, output schema validation, retry/timeout policies, usage & cost caps, safe fallback, backend-only secrets.

## 11. Background Jobs & Error Handling (Sections 35 & 37)
- **Idempotent Background Jobs:** Revision reminders, upcoming session reminders, scheduled progress summaries, due-task processing, periodic analytics, notification delivery, plan maintenance. Critical auth/validation never relies solely on async jobs.
- **Handled Failures:** Missing exam date, invalid timetable, insufficient hours, overlapping commitments, AI provider/schema failure, DB failure, duplicate sessions, failed sync, missed revisions, notification failure, offline edits, conflicting updates, deleted/changed syllabus topics — always honest messages, zero fake success.

## 12. Cross-Module Integration & Data Ownership (Section 40 — 15 Modules)
Authentication · Student Profile · Exam Catalogue · Syllabus Management · AI Teacher · Question Bank · Exam Intelligence · Mock Test · AI Answer Checker · Performance Analytics · Flashcards & Notes · Notifications · Parent & Teacher Accounts (consent-gated) · Subscription System · Admin Dashboard.
Each module owns its canonical records; Study Planner stores references (`linked_ref_type`, `linked_ref_id`) and consumes verified completion events without duplicating business logic.

## 13. Parts 1–10 Final Quality Review (Section 41)
- **Aligned:** Zero contradictions on RBAC, privacy, multi-exam isolation, immutable versioning, honest disclaimers, Hindi/English/Hinglish Unicode, and backend-only secrets.
- **Schema Consolidation Items Before Migrations (4 total):**
  1. Unify `QuestionCollection`/`Item` (Part 6) + `ImportantQuestionCollection`/`Item` (Part 7).
  2. Share `AIProvider`/`AIModelConfiguration` (Part 5) across AI Teacher, Question Gen, Exam Intelligence, Answer Checker, and Study Planner.
  3. Share private file-storage metadata across AI attachments and answer sheets.
  4. Share one unified notification preference/delivery service across Auth security alerts, Mock Tests, Answer Checker, and Study Planner reminders.
- **Unresolved Technical Decisions:** Live SMS/Email/OCR/LLM/STT/TTS/vector/storage/payment providers, web cookie vs. header token storage, deletion grace period, minor/DPDP consent flow, Android offline scope, rank cohort minimum, descriptive confidence calibration, and exact spaced-repetition algorithm parameters (e.g., SM-2 / FSRS variant).

---

## Part 28 Cross-Reference — Adaptive Study Path & Rest Buffers
- Integrates `LearningPath` & `PersonalizedLearningGoal`; requires student approval for major shifts and preserves rest/buffer periods.
