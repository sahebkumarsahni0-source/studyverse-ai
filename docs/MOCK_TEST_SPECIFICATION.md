# STUDYVERSE AI — Mock Test, Exam Simulator & Result Analysis Specification

**Version:** 0.1 (Part 8 — Pre-Implementation Specification)  
**Last Updated:** 2026-12-22  
**Status:** Specification complete — **no code written and no test/rank calculation executed yet.**

---

## 1. Objective & 8 Mock Test Categories
Provides a configurable, India-CBT-style examination simulator without hardcoding a single pattern:
1. **Full-Length Mock Test** (all sections, duration, marking, negative marking)
2. **Subject-Wise Mock Test**
3. **Chapter-Wise Mock Test**
4. **Topic-Wise Mock Test**
5. **Daily Practice Test**
6. **Previous Year Paper Simulation** (preserves genuine year/paper/source metadata & original wording/order)
7. **Custom Mock Test** (configurable by authorised users/students per permissions)
8. **Weak Topic Test** (targets topics with repeated student mistakes)

## 2. Discovery, Instructions & Server-Authoritative Timer
- **Discovery Screen:** Exam switcher, available/completed/in-progress/recommended/recent tests, rich cards (title, exam, category, questions, duration, marks, negative marking, difficulty, language, status), search & filters.
- **Instructions Screen:** 12 required items (exam, title, total Qs, marks, duration, sections, marking, negative marking, navigation, submission, language, warnings); explicit confirmation required before starting.
- **Server-Authoritative Timer:** Backend records `started_at`, duration, and `expires_at`. Never trusts device clock; refresh/reopen never resets timer; countdown shows HH:MM:SS + low-time warning + auto-submit on expiry. **API strictly rejects answers submitted after `expires_at`** even if a background job is delayed.

## 3. CBT Exam Interface & Answer Saving
- **Header:** Exam name, test name, remaining time, Submit Test, language control (if allowed).
- **Question Area:** Number, stem, image/diagram, options/input, save feedback.
- **Navigation Panel (5 Distinct Statuses):** `Not Visited`, `Not Answered`, `Answered`, `Marked for Review`, `Answered and Marked for Review` (never conflating marked with submitted).
- **Footer:** Previous · Save & Next · Mark for Review & Next · Clear Response · Submit Test.
- **Reliable Auto-Save:** Clear states (`Saving`, `Saved`, `Save Failed`, `Retrying`). Never shows `Saved` before backend acknowledgement. Idempotent, concurrency-safe saves; explicit warnings on disconnection/unsynced answers; never claims offline testing unless fully designed & tested.

## 4. Sections, Randomization & Decimal Scoring Engine
- **Sections:** Configurable counts, max marks, section durations, free vs. sequential/restricted navigation, section-specific marking/negative marking.
- **Scoring Engine:** Uses exact decimal representation (`Decimal`, zero float errors) for correct marks, negative penalty, unanswered, partial marks, multi-select rules, numerical tolerance, section- & question-specific rules. Never silently applies unsupported rules or clamps negative scores unless official rules require it.
- **Randomization & Immutable Snapshots:** Random selection/order/option-order where permitted; genuine PYQ simulation keeps original paper order unless labelled otherwise. Once started, an attempt locks snapshots of test version, question version, answer-key version, scoring rules, section config, and order.

## 5. Submission, Result Formulas & Review
- **Manual Submission Confirmation:** Shows total, answered, unanswered, marked for review, not visited, remaining time. Atomic lock + race-condition protection between manual & auto-submit.
- **Exact Formulas:**
  - `Attempted = Correct + Incorrect`
  - `Accuracy = (Correct / Attempted) × 100` (safe zero-attempt guard; never divide by zero)
  - Score follows configured decimal scheme; handles partial/negative/multi-select marks accurately.
  - Never labels mock scores as official examination results.
- **Detailed Review:** Question, student answer, verified correct answer (or unverified warning), status, explanation, marks awarded/deducted, time spent, source, difficulty, topic mapping, plus direct **Ask AI Teacher** launch with full question/answer/topic context.
- **Attempt Comparison:** Historical score/accuracy/time/topic/section comparison across student's own attempts (explicitly warns when comparing different test patterns).

## 6. Rank, Percentile, AI Analysis & Study Planner
- **Rank & Percentile:** Computed strictly within a valid comparable cohort (same test/exam/version), excluding invalid/incomplete attempts, handling ties, displaying sample size & provisional flag, never exposing personal info. Shows *"Insufficient participation for a meaningful rank or percentile."* when sample is too small.
- **AI Performance Analysis:** Grounded strictly in real result data — strengths, weak topics, mistake causes, revision & retry targets.
- **Study Planner Integration:** Opt-in task suggestions (never alters existing study plans without user consent).
- **Bookmarks & History:** Bookmark/remove, completed/in-progress history, retake creates a **new** attempt without overwriting past records.

## 7. Admin Workflow, Security & Versioning
- **8-State Workflow:** `DRAFT` → `AI_CHECKED` → `PENDING_REVIEW` → `EXPERT_VERIFIED` → `APPROVED` → `PUBLISHED` (+ `PAUSED`, `ARCHIVED`). Pre-publish validator checks question count, answers, scoring, sections, duration, instructions, language, syllabus mapping.
- **Security:** Backend-only scoring (never trust frontend scores), ownership checks, attempt locking, rate limiting, hidden answers before review stage, audit trails for answer-key corrections, honest disclaimer that web browsers cannot fully prevent screenshots/cheating.
- **Background Jobs:** Auto-expiry sweep, result generation, performance aggregation, AI summaries, rank calculation, notifications, analytics updates — with reliable retries.

## 8. Database Models (17)
`MockTest`, `MockTestVersion`, `MockTestSection`, `MockTestQuestion`, `MockTestInstruction`, `MockTestAttempt`, `TestAttemptSection`, `StudentResponse`, `StudentResponseHistory`, `TestResult`, `TestSectionResult`, `TestTopicResult`, `TestScoringRule`, `TestAttemptEvent`, `TestBookmark`, `TestReport`, `TestPublicationSchedule` (detailed in `DATABASE_SCHEMA.md`).


---

## 9. Cross-Module Integration & Data Ownership (Section 35)

| Module | Data Ownership | How Mock Test Integrates |
|---|---|---|
| User Authentication | Users, sessions, JWT/cookies | Enforces authenticated access & active account status on every attempt API |
| Student Profile | Multi-exam profiles, language, level | Binds each attempt to an isolated `exam_profile_id` |
| Exam Catalogue | Exams, patterns, durations, marking rules | Supplies configurable templates without hardcoding |
| Syllabus Management | Versions, subjects, chapters, topics | Links test sections & topic breakdown to immutable syllabus versions |
| Question Bank | Questions, options, answers, explanations | Snapshots question/answer versions into `MockTestAttempt.snapshot_json` |
| PYQ System | Genuine paper/year/shift/source metadata | Powers PYQ simulation while preserving original wording & order |
| AI Teacher | Conversations, RAG, explanations | Receives full question/answer/topic context from **Ask AI Teacher** in review |
| Exam Intelligence | Historical frequencies, exam/personal priority | Feeds Weak Topic test generation & receives new accuracy/mistake signals |
| Student Performance | Aggregated topic/subject accuracy & streaks | Updated strictly via completed, locked `TestResult` events (no double-counting) |
| Study Planner | Daily goals & scheduled tasks | Receives opt-in task suggestions after test completion |
| Notifications | Channels, templates, user preferences | Sends test availability, reminders, completion & result alerts |
| Admin Dashboard | Test CRUD, 8-state review, publish, audit | Enforces RBAC for Content Manager, Subject Expert & Super Admin |
| Subscription & Usage | Plans (`Free`/`Pro`/`Premium`), quotas | Gates test creation/access & AI performance summary quotas on backend |

## 10. Parts 1–8 Quality Review (Section 36)
- **Missing Specs (Expected in Upcoming Parts):** AI Handwritten Answer Checker (Part 9), full Study Planner & Revision Engine, Subscription/Payment Gateway details, complete Admin Dashboard UI spec, and Deployment/Windows Setup Guide.
- **Schema Consolidation Flagged:** Unify Part 6 `QuestionCollection`/`Item` and Part 7 `ImportantQuestionCollection`/`Item` into one canonical collection table pair before migrations.
- **Onboarding Count Aligned:** Part 3's 12 steps (including opening Home Dashboard) = Part 4's 11 UI screens → Dashboard.
- **AI Teaching Levels Aligned:** Part 2's 3 onboarding levels (`Beginner`/`Intermediate`/`Advanced`) map cleanly to Part 5's 5 AI Teacher levels.
- **Timer & Scoring Verified (Design Level):** Server-authoritative `expires_at` enforced on API writes; atomic manual/auto-submit lock prevents race conditions; `Decimal` math prevents float drift; zero-attempt division guard specified.
- **Privacy & RBAC Verified (Design Level):** Private attempts, results, AI summaries, and parent exclusions remain strictly separated from shared cohort rank/percentile calculations.
- **Unresolved Decisions Before Architecture Sign-Off:** Live SMS/Email provider selection, web cookie vs header token strategy, deletion grace period, minor/DPDP consent workflow, AI/OCR/STT/TTS/vector-store providers, payment gateway & plan pricing, Android offline scope, and minimum cohort size threshold for rank/percentile display.
