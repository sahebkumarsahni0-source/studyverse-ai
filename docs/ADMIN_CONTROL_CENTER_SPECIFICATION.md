# STUDYVERSE AI — Admin Control Center, Platform Operations, Content Management & System Configuration Specification

**Document Status:** Draft v0.1 — Part 18 (Sections 1–29 Received; Section 30+ Pending)  
**Last Updated:** 2026-12-22  
**Phase:** Phase 0 — Specification Collection (Pre-Architecture; No Application Code Written)  
**Preserved Requirements:** Parts 1–17 fully preserved without weakening security, privacy, consent, or verification rules.

---

## Critical Constraints
1. No application coding yet; wait for remaining Part 18 sections and Part 19 before implementation.
2. Zero fake admin data, fake users, fake payments, fake verification badges, or fake reports.
3. Every admin action must be enforced by backend RBAC permissions (never frontend-only checks).
4. Sensitive actions require immutable/tamper-evident audit logs.
5. Laptop/desktop-first layout with responsive mobile support for essential operations.
6. Admin credentials and provider secrets never exposed to frontend code.

---

## 1. Main Objective
Modular, secure, scalable Admin Control Center covering: students & user accounts, parents & teachers, subject experts & content managers, exams & syllabus, Question Bank & PYQs, AI-generated content, AI Teacher config, Mock Tests, Study Planner, Video Courses & Live Classes, Current Affairs, Notes & materials, Community, Doubt Solving, Assignments, Subscriptions & Payments, Notifications, Customer Support, Platform Settings, Security & Audit Logs, and System Health / Ops Monitoring.

## 2. Admin Dashboard Home
Role-specific dashboard with real DB-backed metrics, date filters, and comparisons (never hardcoded; clear unavailable/empty states when missing):
- Total registered users, active users, new registrations, students by exam.
- Verified teachers, pending teacher verification.
- Published courses, published questions, pending content reviews.
- Active subscriptions, payment summaries.
- Open support tickets, pending reports.
- AI usage, AI cost.
- Failed background jobs, system health.

## 3. Admin Roles & Least-Privilege RBAC
12 separate administrative roles:
1. `Super Admin`
2. `Support Admin`
3. `User Manager`
4. `Content Manager`
5. `Subject Expert`
6. `Examination Manager`
7. `AI Manager`
8. `Finance Admin`
9. `Community Moderator`
10. `Teacher Manager`
11. `Technical Operations Admin`
12. `Security Auditor`

Per-role permission dimensions: allowed modules, view, create, edit, delete, approve, publish, export, financial permission, and sensitive-data access. Enforced strictly on every protected backend API.

## 4. Admin Login & Security
Separate admin auth flow: email/password, MFA, secure session management, expiry, device/session visibility, suspicious login detection, attempt limits, password reset, lockout, logout-all-devices, step-up verification for high-risk actions, hashed secrets/credentials only (zero plaintext).

## 5. User & Account Management
Search/filter by account type, registration date, verification status; view permitted profile, account status, subscription status, activity; handle reported accounts, recovery requests, and deletion requests.
- **Account States:** `Pending Verification`, `Active`, `Locked`, `Suspended`, `Disabled`, `Deletion Requested`, `Deleted or Anonymized` (with mandatory reasons & timestamps).
- **Privacy Guard:** Never expose private student chats or uploaded documents unless permitted by a lawful, explicitly authorized support/safety workflow.

## 6. User Verification & Account Support
Verification workflows for students, teachers, instructors, subject experts, parents, and admin accounts: `Verification pending` → `Document submitted` → `Under review` → `Approved` / `Rejected` / `Additional information required`. Secure evidence storage, restricted access, reviewer identity/decision/reason/timestamp logged, no fabricated badges.

## 7. Exam Catalogue & Syllabus Management
Manage exams, authorities, eligibility, stages, subjects, chapters, topics, syllabus, exam patterns, marks/negative marking, duration, language availability, official source refs. Versioned syllabus (never overwrite history) with review/approval workflow before public changes.

## 8. Question Bank & PYQ Management
Support Verified PYQs, teacher-verified important Qs, AI-generated practice Qs, teacher-created Qs, and student-submitted Qs. Add/edit, review answers/explanations, map exams/topics, difficulty, marks, corrections, duplicate detection, retire/archive, review student reports. Preserve PYQ source/year/paper; never label AI-generated questions as actual PYQs.

## 9. Content Review & Publishing Workflow
Central workflow: `Draft` → `AI Checked` → `Pending Review` → `Verified` → `Published` (plus `Needs Revision`, `Rejected`, `Archived`, `Removed`). Applies to questions, answer keys, explanations, Current Affairs, notes, courses, videos, teacher materials, study resources. Stores reviewer info & version history; human review required before marking verified.

## 10. Current Affairs & News Management
Daily/Weekly/Monthly, Bihar, National, International, Govt Schemes, Reports & Indexes, Appointments, Sports & Awards, exam-oriented summaries. Tracks source, publication date, event date, review status, corrections & retractions. No unverified AI summaries published as facts.

## 11. Video Course & Live Class Management
Manage instructors & verification, courses, structure, video review/publication, playlists, syllabus mapping, subtitles/transcripts, live scheduling, registrations, class reports, recording permissions, paid access control. Private meeting links & protected video URLs never exposed to unauthorized users. Tracks licensing & instructor permissions.

## 12. Teacher, Parent & Assignment Management
Teacher verification/status/subject mapping, class & assignment management, assignment reporting, submission status, parent-student connection complaints, teacher-parent communication reports. Admins cannot bypass student consent or parent permissions; role/purpose-restricted educational data access.

## 13. AI Configuration & Provider Management
Configurable provider, model ID, enabled modules, selection rules, request/token/cost limits, timeouts, retries, fallbacks, usage quotas across AI Teacher, Important Q Intelligence, Answer Checker, Question Gen, Current Affairs Summaries, Study Planner, Video Assistant, Doubt Solver, and Moderation. API keys backend secret-managed only; never claim connected until credentials & integration are tested.

## 14. AI Prompt & Model Version Management
Versioned prompts per module: view, create, edit, test, compare outputs, approve, rollback, change history. Ordinary admins cannot alter critical safety rules. Uploads/retrieved docs treated as untrusted (prompt-injection & data-disclosure defenses).

## 15. AI Quality, Usage & Cost Monitoring
Track request volume, success/failure, latency, token usage, estimated cost, provider/model/module usage, quota consumption, fallback frequency, user feedback, reported incorrect answers. Unusual cost/usage alerts; transparent estimates when exact billing unavailable; returning output ≠ verified correctness.

## 16. Subscription & Payment Management
Finance Admin module for Free/Pro/Premium plans (pricing, features, limits, duration, trials, renewals, expiry, cancellation) and payments (transactions, status, gateway ref, refunds, failures, reconciliation, webhook history). Backend-verified only (never activate on frontend success alone); refunds audited; never display full card numbers, OTPs, or payment passwords.

## 17. Notification & Communication Management
Push, email, SMS, in-app; study/exam/live-class/subscription/assignment/security notices. Templates with lifecycle: `Draft` → `Preview` → `Approval` → `Scheduled` → `Sending` → `Sent` / `Failed` / `Cancelled`. Respects user prefs, permissions, quiet hours, bulk-promo consent, and provider delivery tracking.

## 18. Community Moderation & Report Management
Review reports on posts, comments, replies, legally permitted messages, profiles, images, doubts, abuse, spam, impersonation, copyright. Actions: review, remove, warn, temp restrict, suspend, appeal & decision. Human review for sensitive actions; logged; moderators lack unrestricted private data access.

## 19. Customer Support & Help Desk
Categories: Login/Account, OTP/Verification, Subscription, Payment, AI Teacher, Mock Test, Answer Checking, Video Learning, Live Classes, Study Planner, Technical Error, Privacy & Security, Other.
Statuses: `Open`, `Assigned`, `In Progress`, `Waiting for User`, `Escalated`, `Resolved`, `Closed`.
Features: assignment, priority, internal notes (hidden from students), user replies, attachments, history, escalation, resolution reason. No unapproved SLA promises.

## 20. Platform Settings & Feature Flags
Platform name, logo, contact info, supported/default languages, maintenance mode, registration toggle, feature flags (safe staged rollout), upload/rate limits, notification/subscription/AI limit settings. Cannot accidentally disable critical security; changes logged.

## 21. Integration & Service Management
Status dashboard for AI, SMS, Email, FCM, Payment Gateway, Object Storage, Video Streaming, Live Class, Analytics, and other approved integrations. Shows status, last success/failure, config status, limits, safe error summaries. Zero secrets shown; never mark active unless successfully tested.

## 22. Audit Logs & Admin Activity
Immutable/tamper-evident audit trail: admin ID, action, target resource, timestamp, old/new value where appropriate, reason, request/correlation ID, security context. Tracks suspensions, permission changes, approvals, publications, refunds, subscription/AI/security changes, exports, deletion requests. Ordinary admins cannot edit/erase logs.

## 23. Security Alerts & Admin Protection
Monitors repeated failed logins, suspicious patterns, unusual admin activity, unexpected permission changes, abnormal API traffic, takeover signals, unusual exports, repeated payment failures, AI abuse. Supports session revocation, lockdown, emergency permission restriction, incident records, controlled emergency access (documented & reviewed afterward).

## 24. System Health & Background Job Monitoring
Monitors Backend API, DB, Redis, Celery workers, queues, storage, video processing, AI providers, notifications, payment webhooks, error rates, response times. Tracks running/completed/failed jobs, retries, durations, safe error details (no secrets/sensitive content).

## 25. Backup, Restore & Disaster Recovery
DB & file storage backups, schedules, retention, encryption, integrity checks, restore procedures, recovery testing, documented RPO & RTO. Never claim backups succeeded without verification; strict permissions on restore (overwrite risk).

## 26. Data Privacy, Retention & Deletion
User data access, export, deletion, correction requests, consent records, retention policies, legal retention exceptions, anonymization. Restricted sensitive access; audited deletions/anonymizations.

## 27. Admin Analytics & Business Reports
User growth, active students, exam popularity, course engagement, learning activity, mock-test participation, question performance, AI usage, subscription growth, revenue summaries, payment failures, support trends, content review workload. Date filters, authorized exports, aggregated/anonymized by default.

## 28. Bulk Import, Export & Data Validation
Controlled CSV/XLSX import/export for exam catalogue, syllabus, questions, answer keys, explanations, Current Affairs, course metadata, teacher info. Pre-import format/column/duplicate/FK/value validation, error report, preview, explicit confirmation. Cannot bypass content verification; personal/financial exports protected.

## 29. Admin Database Design (30 Proposed Entities — To Reconcile Against Parts 1–17)
`AdminProfile`, `AdminRole`, `AdminPermission`, `AdminRolePermission`, `AdminSession`, `AdminMFA`, `AdminLoginAttempt`, `AdminAuditLog`, `AdminSecurityAlert`, `PlatformSetting`, `FeatureFlag`, `IntegrationConfig`, `AIProviderConfig`, `AIModelConfig`, `AIPromptVersion`, `AIUsageRecord`, `ContentReview`, `SupportTicket`, `SupportTicketMessage`, `NotificationTemplate`, `NotificationCampaign`, `NotificationDelivery`, `ModerationReport`, `ModerationAction`, `ModerationAppeal`, `BackupRecord`, `SystemHealthRecord`, `DataRequest`, `BulkImportJob`, `BulkExportJob`.
*(Note: Consolidation against existing shared models — e.g., `AIProvider`/`AIModelConfiguration` from Part 5, `ModerationReport`/`Action`/`Appeal` from Part 16, `Notification*` from Parts 10/13/16, `ContentReview` from Parts 6/8/9/12/13, and `BulkImportJob` from Part 12 — will be finalized once the rest of Part 18 arrives.)*

---

## Pending Sections
- **Section 30:** Admin API Architecture (and any subsequent sections of Part 18).

---

## 30. Admin API Architecture (`/api/v1/admin/`)
Protected RESTful API namespaces (all requiring `AdminSession` + MFA + RBAC permission + pagination + schema validation + standardized error envelopes + correlation ID):
- **Auth & RBAC:** `/auth/` (login, mfa-verify, refresh, logout, logout-all, sessions, step-up, password-reset), `/roles/`, `/permissions/`
- **Dashboard & Analytics:** `/dashboard/stats/`, `/analytics/business/`
- **Users & Verification:** `/users/`, `/users/{id}/status/`, `/verifications/`
- **Exams & Content:** `/exams/`, `/syllabus/`, `/questions/`, `/content-reviews/`, `/current-affairs/`, `/courses/`, `/instructors/`, `/live-classes/`
- **AI Ops:** `/ai/providers/`, `/ai/models/`, `/ai/prompts/`, `/ai/usage/`
- **Finance:** `/subscriptions/`, `/plans/`, `/payments/`, `/refunds/`, `/webhooks/history/`
- **Comms, Moderation & Support:** `/notifications/templates/`, `/notifications/campaigns/`, `/moderation/reports/`, `/moderation/appeals/`, `/support/tickets/`
- **Ops, Security & Data:** `/settings/`, `/feature-flags/`, `/integrations/`, `/audit-logs/` (read-only), `/security-alerts/`, `/system/health/`, `/system/jobs/`, `/backups/`, `/data-requests/`, `/bulk/imports/`, `/bulk/exports/`

Standard contracts: cursor/page pagination (`page`, `page_size`, `count`, `next`, `previous`), structured validation errors (`code`, `message`, `field_errors`, `request_id`), `403` without revealing unauthorized data existence, `429` rate limits, idempotency keys for financial/bulk mutations.

## 31. Admin UI, Accessibility & Operational Experience
- Desktop/laptop-first shell with responsive mobile fallback for essential ops (approvals, alerts, ticket triage).
- Layout: collapsible sidebar navigation, top bar (global search, notifications, profile menu), role-specific dashboard cards, filterable/sortable paginated data tables, detail drawers/panels, review queues, activity timelines.
- Safety UX: hide unauthorized action buttons (still enforced server-side), mandatory confirmation dialogs (with typed reason/confirm) for high-risk actions, clear loading/empty/error/unavailable states (never blank or fake numbers).
- Accessibility: WCAG AA contrast, semantic ARIA labels, keyboard navigation, readable typography (`DESIGN_SYSTEM.md` tokens reused).

## 32. Testing Matrix (44 Planned Tests — 0 Executed)
Admin login, MFA, session expiry, role permissions, permission escalation prevention, user search, user suspension, account recovery, deletion requests, teacher verification, exam catalogue, syllabus versioning, question management, PYQ provenance, content approval, Current Affairs management, video management, live class management, AI provider config, prompt versioning, AI usage tracking, payment reconciliation, refund permissions, subscription management, notification templates, notification delivery status, community moderation, appeals, support tickets, feature flags, integration health, audit log integrity, security alerts, background jobs, backup & restore, data export, data deletion, bulk import validation, admin dashboard analytics, sensitive-data access control, mobile responsiveness, accessibility, API security, cross-module permissions.

---

## Parts 1–18 Cross-Module Review, Conflicts & Unresolved Decisions
1. **Role Count Alignment:** Part 3 defined 9 overall platform roles (including 5 admin sub-roles); Part 18 expands administrative RBAC to **12 specialised admin roles**. Reconcile as 1 canonical RBAC table mapping Part 3's 5 admin roles into Part 18's 12 least-privilege roles before migrations.
2. **Schema Consolidations (New from Part 18):**
   - Reuse Part 5 `AIProvider`/`AIModelConfiguration` instead of duplicating `AIProviderConfig`/`AIModelConfig`.
   - Reuse Part 16 `ModerationReport`/`ModerationAction`/`ModerationAppeal` rather than creating duplicate admin tables.
   - Reuse Part 12 `BulkImportJob` (extend to support exams, syllabus, Current Affairs, courses, teachers).
   - Unify `NotificationTemplate`/`NotificationCampaign`/`NotificationDelivery` across Parts 10, 13, 16, and 17.
   - Unify `ContentReview` across Questions, Answer Keys, Current Affairs, Courses, Videos, and Notes.
3. **Privacy Boundary Check:** Admin panel has zero routine browse access to student AI conversations, personal notes, DMs, private uploaded sheets, or parent-student-excluded data.
4. **Companion Specs Created:** `ADMIN_ROLE_PERMISSION_MATRIX.md`, `ADMIN_SECURITY_SPECIFICATION.md`, `CONTENT_MANAGEMENT_WORKFLOW.md`, `AI_MANAGEMENT_SPECIFICATION.md`, `PAYMENT_MANAGEMENT_SPECIFICATION.md`, `SUPPORT_SYSTEM_SPECIFICATION.md`, `SYSTEM_OPERATIONS_SPECIFICATION.md`, `DATA_PRIVACY_AND_RETENTION.md`.
5. **Unresolved Decisions:** Numeric RPO/RTO targets, backup retention windows, MFA method policy (TOTP vs. WebAuthn mandatory for `Super Admin`), dual-approval threshold for high-value refunds/restores, DPDP legal-retention durations, and final payment gateway/live-service providers.

---

## Part 19 Cross-Reference — Admin Search Management
- Integrates `/api/v1/admin/search/` (`SEARCH_ADMIN_GUIDE.md`): aggregated search analytics & zero-result gap analysis (no individual student search histories), synonym dictionaries, ranking weights (cannot misrepresent unverified items as verified), indexing error monitor, and controlled reindex triggers with `AdminAuditLog`.

---

## Part 22 Cross-Reference — Admin Security Dashboard & Incident Register
- Integrates `/api/v1/admin/security/`: alerts, failed-login trends, lockouts, active `SecurityIncident` register, API abuse, dependency alerts, integration health, backup status, and read-only audit history (restricted to authorized security staff).

---

## Part 24 Cross-Reference — Admin Support Control Center
- Extends `/api/v1/admin/support/`: 8 teams, agent queues, SLA settings, help article/category management, AI support config, escalation rules, complaint review, abuse checks, and audit logs.

---

## Part 25 Cross-Reference — Moderator Dashboard & Trust/Safety Queues
- Integrates `/api/v1/admin/moderation/`: flagged case queues, AI confidence/context review, appeals, warnings/restrictions, copyright complaints, encrypted evidence access logs, and specialist child-safety escalation.

---

## Part 26 Cross-Reference — Admin Reward Control Center
- Integrates `/api/v1/admin/rewards/`: point rules, levels, badges, streaks, challenges, referral/affiliate campaigns, commission rules, redemption catalogue, leaderboards, fraud alerts, and audited payout approvals.
