# STUDYVERSE AI — Master Database Architecture & Consolidation Registry

**Version:** 0.1 (Part 29) · **Last Updated:** 2026-12-22  
**Target Engine:** PostgreSQL + `pgvector` (UTF-8 end-to-end) · **Status:** Pre-migration blueprint.

---

## Canonical Registry Summary
- **Canonical-Numbered Draft Entries (Parts 1–28):** **410** in `DATABASE_SCHEMA.md`.
- **Mandatory Consolidations Before Generating Migrations (~24 duplicate/overlapping proposals merged):**
  1. `QuestionCollection`/`Item` (Parts 6, 12) + `ImportantQuestionCollection`/`Item` (Part 7) → 1 shared collection schema.
  2. `StudentTopicPerformance` (Part 7) + `TopicPerformanceSummary` (Part 11) + `TopicMasterySnapshot` (Part 28) → 1 authoritative mastery snapshot layer.
  3. `QuestionLicense` (Part 12) + `QuestionSourcePermission` (Part 6) + `VideoLicense` (Part 15) → 1 shared licensing model.
  4. `AIProviderConfig`/`AIModelConfig` (Part 18) → Part 5 `AIProvider`/`AIModelConfiguration` inside `ai_core`.
  5. Private file attachment tables (Parts 5, 9, 11, 13, 14, 16, 17, 24) → 1 `core.StoredFile` abstraction w/ module link tables.
  6. `StudyNotificationPreference` (10), `NewsNotificationPreference` (13), `CommunityNotification` (16), Part 18 `Notification*` → Part 20 canonical notification models (11 tables).
  7. `NoteRevisionSchedule` (14) → Part 10 `RevisionSchedule`.
  8. `OCRResult`/`DocumentExtractionJob` (14) → Part 9 `OCRProcessingJob`/`ExtractedAnswerText`.
  9. `InstructorProfile` (15) → Part 3 `TeacherProfile` + unified verification.
  10. `ParentReport` (17) → Part 11 `PerformanceReport`.
  11. `ModerationReport`/`Action`/`Appeal` (Parts 16, 18, 25) → 1 canonical `moderation` schema.
  12. `BulkImportJob` (Parts 12, 18) → 1 shared import/export job model.
  13. `LocalizedContent` (Part 27) + `QuestionTranslation` (Part 12) → 1 canonical translation layer.
  14. `DeviceRegistration` (Part 23) + `NotificationDevice` (Part 20) → 1 unified device registry.
  15. `AuditLog` / `SecurityAlert` / `DataRequest` / `MFA` (Parts 3, 18, 22, 24, 25, 26, 28) → unified `security` & `admin_center` audit/alert infrastructure.
  16. `WalletLedger` (Part 21 conditional) ↔ `RewardLedger` (Part 26) → strict single monetary ledger with separated balance-type enum.

## Global Schema Standards
- Consistent UUID/bigint PK policy, `created_at`/`updated_at` UTC timestamps, soft-delete only where appropriate (never hard-deleting finalized financial/audit records), immutable version snapshots for historical mock tests/syllabi/invoices, and `Decimal`/paise precision for all money.
