# STUDYVERSE AI — Database Master Reference (Pre-Migration Blueprint)

**Version:** 1.0-spec (Part 30) · **Last Updated:** 2026-12-22  
**Target Engine:** PostgreSQL + `pgvector` (UTF-8 end-to-end) · **Code Status:** Blueprint only (zero SQL or Django models generated yet).

---

## 1. Summary
- **Draft Canonical-Numbered Entities (Parts 1–28):** **410** in `DATABASE_SCHEMA.md`.
- **Mandatory Consolidation Groups (Part 29):** **16** groups merging ~24 overlapping/duplicate proposals into single authoritative schemas **before** generating initial Django migrations.
- **Global Rules:**
  - Consistent PK strategy (`UUID` for externally exposed/distributed/offline-synced entities; `BigAutoField` or `UUID` per module consistency).
  - UTC `created_at` / `updated_at` timestamps everywhere; local timezone conversion only at display/streak/scheduler boundaries.
  - Exact `Decimal`/paise integer storage for all financial figures (never floating-point).
  - **Never hard-delete** finalized financial records, invoices, ledger entries, historical mock-test attempts, question versions, or append-only audit logs.

---

## 2. Module-by-Module Ownership & Core Table Groups
| Layer | Django App | Canonical Domain Tables (Consolidated) | Key Retention & History Rule |
|---|---|---|---|
| L0 | `core` | `StoredFile` (unified private attachment layer), `PlatformSetting`, `FeatureFlag`, `BulkImportExportJob` | Soft-delete files w/ orphan cleanup; immutable flag audit |
| L0 | `security` | `UserSession`, `MFACredential`, `ConsentRecord`, `SecurityIncident`, `SecurityAlert`, `DataRequest`, `AuditLog` (append-only) | Never mutate/delete audit logs; legal retention |
| L0 | `localization` | `Language`, `TranslationKey`, `LocalizedContent` (unified w/ `QuestionTranslation`), `GlossaryTerm`, `AccessibilityPreference` | Versioned approved translations |
| L0 | `accounts` | `User`, `Role`, `Permission`, `StudentProfile`, `TeacherProfile` (unified w/ `InstructorProfile`), `ParentProfile`, `DeviceRegistry` (unified Parts 20/23) | Account deletion anonymizes PII while keeping financial/audit integrity |
| L1 | `ai_core` | `AIProvider`, `AIModelConfiguration`, `PromptTemplateVersion`, `AIUsageLog`, `AICostBudget` | Retain prompt version & token cost logs |
| L1 | `notifications` | 11 canonical Part 20 tables (`Notification`, `Template`, `Preference`, `DeliveryLog`, `DLQ`, etc.) | Consolidates Parts 10/13/16/18 duplicates |
| L1 | `billing` | 17 Part 21 tables (`Plan`, `Subscription`, `PaymentOrder`, `PaymentTransaction`, `WebhookEvent`, `Invoice`, `Refund`, `Coupon`, `UsageQuota`, etc.) | Permanent financial retention (statutory) |
| L1 | `search` | 10 Part 19 tables (`SearchIndexEntry`, `SearchEmbedding`, `RecentSearch`, `SavedSearch`, `SearchAlert`, etc.) | Private recent searches deletable by user |
| L1 | `moderation` | Unified `ModerationReport`, `ModerationAction`, `ModerationAppeal` + Part 25 safety/evidence tables (11 net-new) | Strict ACL encryption for CSAM/evidence |
| L2 | `exams` | `BoardAuthority`, `ExamCategory`, `Exam`, `ExamConfigVersion` (25-field immutable), `Stage`, `Subject`, `Chapter`, `Topic` | Historical exam versions immutable |
| L2 | `question_bank` | `Question` (canonical identity), `QuestionVersion`, `PYQSource`, `QuestionLicense` (unified w/ `VideoLicense`), `QuestionCollection` (unified Parts 6/7/12) | Separate Verified PYQ / Teacher-Verified / AI-Generated |
| L2 | `current_affairs` | `CurrentAffairsArticle`, `SourceReference`, `TopicLink`, `QuizLink` | Retain primary source URL & publication date |
| L2 | `video_learning` | `VideoCourse`, `VideoLesson`, `LiveSession`, `VideoTranscript`, `DownloadPermission` | Licensed-only offline tracking |
| L3 | `ai_teacher` | `AIConversation`, `AIMessage`, `RAGCitation`, `UnderstandingCheck` | Owner-only privacy; zero peer access |
| L3 | `exam_intelligence` | `TopicPriorityScore`, `FrequencyMetric`, `ExamWeightageSnapshot` | Recomputed versioned snapshots |
| L3 | `mock_tests` | `MockTestTemplate`, `MockTestVersion`, `TestAttempt`, `AttemptResponse`, `TestResult` | Frozen snapshot of questions/marking scheme per attempt |
| L3 | `answer_checker` | `HandwrittenSubmission`, `OCRProcessingJob` (unified w/ Part 14), `ExtractedAnswerText`, `RubricEvaluation` | Always labelled AI-estimate unless teacher-reviewed |
| L3 | `notes` | `Note`, `FormulaCard`, `Flashcard`, `Bookmark`, `LibraryItem` | Sync version tokens for offline edits |
| L3 | `community` | `DoubtThread`, `DoubtReply`, `Reaction`, `AcceptedSolution` | Moderation-gated; minor-safe DM restrictions |
| L4 | `analytics` | `TopicMasterySnapshot` (unified Parts 7/11/28), `PerformanceReport` (unified w/ `ParentReport`), `ReadinessEstimate` | Clearly separate measured vs. AI-estimated |
| L4 | `study_planner` | `StudyPlan`, `StudyTask`, `RevisionSchedule` (unified Parts 10/14), `StreakRecord` | Rest/buffer days preserved |
| L4 | `personalization` | `StudentLearningProfile` (editable), `JourneyStage`, `Recommendation`, `RecommendationFeedback` (15 net-new) | Zero sensitive inference; user export/delete |
| L4 | `rewards` | 25 Part 26 tables (`PointTransaction`, `Badge`, `Challenge`, `Referral`, `AffiliateProfile`, `RewardLedger` w/ 5 separated balance types, `PayoutRequest`) | Strict append-only monetary ledger |
| L4 | `offline` | 11 Part 23 tables (`DownloadPackage`, `SyncQueueEntry`, `SyncConflict`, `SyncCheckpoint`, `LocalBackupMeta`) | Conflict-preserving; never silently overwrite |
| L5 | `portals` | `ParentStudentLink` (consent-gated), `Assignment`, `AssignmentSubmission`, `TeacherFeedback` (21 Part 17 models) | Revocable consent links |
| L5 | `support` | `SupportTicket`, `SupportTicketMessage` (reused Part 18), `is_internal` notes, `HelpArticle`, `FeatureRequest` (14 net-new) | Hide internal staff notes from end users |
| L5 | `admin_center` | `AdminRoleAssignment`, `WorkflowApproval`, `SystemHealthSnapshot`, `BackupJobRecord` | Dual approval for high-value actions |
| L5 | `dashboard` | Read-optimized cached views/aggregations only | Zero duplicate source-of-truth tables |

---

## 3. Mandatory 16 Consolidation Groups (Resolve Before Phase 2 Migrations)
Refer to `MASTER_DATABASE_ARCHITECTURE.md` for the exact 16-group merge mapping (`QuestionCollection`, `TopicMasterySnapshot`, `License`, `AIProvider`, `StoredFile`, `Notifications`, `RevisionSchedule`, `OCRProcessingJob`, `TeacherProfile`, `PerformanceReport`, `Moderation`, `BulkImportExportJob`, `LocalizedContent`, `DeviceRegistry`, `Audit/Security`, `Wallet/RewardLedger`).
