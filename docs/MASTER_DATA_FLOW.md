# STUDYVERSE AI — Master Learning & Event Data Flow

**Version:** 0.1 (Part 29) · **Last Updated:** 2026-12-22

---

## Canonical Example: Student Answers a Question (11-Step Reliable Flow)
1. Validate question version & attempt authorization (`question_bank` / `mock_tests`).
2. Save answer atomically (PostgreSQL transaction).
3. Calculate result using exact rules (`Decimal`, negative/partial marking).
4. Emit idempotent `LearningEvent` (dedupe key).
5. Async update `analytics` metrics.
6. Update topic mastery evidence (`analytics` authoritative owner).
7. Refresh weak-topic classification.
8. Refresh `personalization` recommendations & `search` signals.
9. Update `study_planner` revision queue & SR intervals.
10. Update `study_planner` schedule suggestions (requires consent for major shifts).
11. Evaluate eligible `rewards` points, streak, badge, and mission awards.

**Fault Isolation:** An analytics, recommendation, or reward worker failure **never** corrupts or rolls back the original saved answer submission.

## Metric Ownership (Single Source of Truth)
- `Accuracy`, `Completion`, `Active Study Time`, `Mastery`: Owned by **`analytics`**.
- `Revision Status`: Owned by **`study_planner`**.
- `Learning Streak`: Owned by **`rewards`** (fed by verified `study_planner`/`analytics` events).
