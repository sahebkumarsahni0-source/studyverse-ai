# STUDYVERSE AI — Assignment Management Specification

**Version:** 0.1 (Part 17) · **Last Updated:** 2026-12-22  
**Status:** Specification complete — **no code written or claimed operational.**

---

## 1. Assignment Creation & 12 Types
- **Fields:** Title, desc, exam, class, subject, chapter, topic, instructions, questions, attachments, start date, deadline, max marks, rubric criteria, allowed submission formats, late submission rules, publication status (individual or class-targeted).
- **12 Types:** MCQ, short answer, long answer, math solutions, science diagrams, handwritten answers, typed answers, PDF, image, research task, practical work, revision exercise.

## 2. Student Submission, Deadlines & 9 Statuses
- **Workflow:** View instructions → start → save draft → upload attachments (validated size/type) → submit (duplicate-safe, poor-network tolerant) → confirm → check status → view feedback → resubmit if allowed.
- **Timezone Safety:** Stored in UTC, displayed in user's local timezone; no silent timezone-mismatch rejections.
- **9 Statuses:** `Upcoming` · `Open` · `Submitted` · `Under Review` · `Evaluated` · `Returned for Correction` · `Resubmission Required` · `Overdue` · `Closed`.

## 3. Grading, AI-Assisted Checking & Feedback
- **Grading:** Marks awarded/max, question-wise marks, configurable rubrics, preliminary vs. finalized states, full grading audit history on mark edits.
- **AI-Assisted Checking (Part 9 Bridge):** OCR, extraction, rubric suggestions, missing points, grammar, step-wise math, suggested marks — clearly labelled AI suggestions. **AI never silently finalizes official teacher grades**; teacher reviews/edits/rejects and requests clearer submission on low OCR confidence.
- **Structured Feedback:** Conceptual understanding, accuracy, presentation, reasoning, language, completeness, improvement suggestions (supports follow-up Qs, linked to submission version).

## 4. Parts 1–17 Review & Cross-Module Integration (15 Modules)
Integrated via canonical UUIDs with Auth, Profiles, Exam Catalogue, AI Teacher, Question Bank, Mock Test, AI Answer Checker, Study Planner, Performance Analytics, Notes, Video Learning, Community/Doubts, Notifications, Admin Dashboard, and Subscriptions.
- **Totals:** **~266 planned DB entities** (reusing Part 3/15 identities; **15 schema consolidation items tracked** including unifying `ParentReport` with `PerformanceReport` & `TeacherAnnouncement` with shared notices) and **440+ planned test cases (0 executed)**.
- **Unresolved Decisions:** Exact DPDP minor/parental-consent rules, live providers (SMS/Email/OCR/LLM/STT/TTS/vector/storage/payment/news/video/live-class), DM v1 scope, web cookie vs. header token auth, deletion grace period, Android offline/DRM, rank cohort min size, descriptive calibration, SR params, aggregation cadences, coding-Q sandbox, rich-text/canvas libs.
