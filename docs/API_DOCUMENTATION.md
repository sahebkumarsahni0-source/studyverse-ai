# STUDYVERSE AI — API Documentation (Planned)

**Version:** 0.1 (Part 3 — Account, Auth & Access Control Endpoints)  
**Last Updated:** 2026-12-22  
**Status:** Planned endpoint blueprint (no code implemented yet).  
**Base Prefix:** `/api/v1/`

---

## 1. Registration & Verification
- `POST /api/v1/auth/register/email/` — Register with email & password (sends verification email).
- `POST /api/v1/auth/register/phone/` — Start phone registration (triggers OTP request).
- `POST /api/v1/auth/otp/send/` — Request OTP (rate-limited, anti-enumeration).
- `POST /api/v1/auth/otp/verify/` — Verify OTP and mark phone verified / issue auth tokens.
- `POST /api/v1/auth/email/verify/` — Validate single-use email verification token.
- `POST /api/v1/auth/email/resend/` — Resend verification email (rate-limited).
- `POST /api/v1/auth/google/` — Verify Google ID token server-side; register or safely link existing account.

## 2. Login, Tokens & Password Management
- `POST /api/v1/auth/login/` — Email/phone + password login (generic error on failure).
- `POST /api/v1/auth/token/refresh/` — Rotate refresh token & issue new access token.
- `POST /api/v1/auth/logout/` — Revoke current session.
- `POST /api/v1/auth/logout-all/` — Revoke all active sessions for the user.
- `POST /api/v1/auth/password/set/` — Set password (for OAuth/OTP-only accounts).
- `POST /api/v1/auth/password/change/` — Authenticated password change (notifies user).
- `POST /api/v1/auth/password/forgot/` — Trigger expiring reset token (non-enumerating).
- `POST /api/v1/auth/password/reset/` — Consume single-use reset token & update password.

## 3. Sessions & Security
- `GET /api/v1/auth/sessions/` — List current user's active sessions (minimal device info).
- `DELETE /api/v1/auth/sessions/{session_id}/` — Revoke a specific session.
- `POST /api/v1/auth/sessions/revoke-others/` — Revoke all sessions except current.

## 4. Onboarding & Student Profile
- `GET /api/v1/student/profile/` — Retrieve authenticated student profile.
- `PATCH /api/v1/student/profile/` — Update permitted profile fields (backend-validated).
- `POST /api/v1/student/onboarding/` — Submit onboarding steps (supports skipping optional fields).
- `GET /api/v1/student/exam-profiles/` — List isolated exam profiles.
- `POST /api/v1/student/exam-profiles/` — Add a new isolated exam profile.
- `PATCH /api/v1/student/exam-profiles/{id}/` — Switch active profile or update profile goals.

## 5. Parent Account & Consent Linking
- `POST /api/v1/parent/register/` — Register parent account.
- `POST /api/v1/parent/invitations/` — Student invites parent (or parent requests link).
- `POST /api/v1/parent/invitations/{id}/approve/` — Student approves connection.
- `POST /api/v1/parent/invitations/{id}/reject/` — Student rejects connection.
- `POST /api/v1/parent/connections/{id}/revoke/` — Revoke active parent-student link.
- `GET /api/v1/parent/dashboard/` — Permitted progress reports for approved linked students only.

## 6. Teacher / Subject Expert
- `GET /api/v1/teacher/dashboard/` — Assigned subjects & review queue.
- `GET /api/v1/expert/reviews/` — Pending verification tasks.
- `POST /api/v1/expert/reviews/{id}/decision/` — Approve, reject, or add correction notes.

## 7. Account Deletion & Privacy
- `POST /api/v1/account/deletion-request/` — Submit deletion request with confirmation.
- `POST /api/v1/account/deletion-request/cancel/` — Cancel during grace period.
- `GET /api/v1/account/deletion-request/status/` — Check deletion status and retention summary.

## 8. Admin Management (RBAC-Protected)
- `POST /api/v1/admin/auth/login/` — Dedicated admin login path.
- `GET /api/v1/admin/users/` — Search/filter users (role-scoped).
- `PATCH /api/v1/admin/users/{id}/status/` — Suspend / lock / disable / reactivate account.
- `POST /api/v1/admin/users/{id}/roles/` — Assign/revoke roles (Super Admin only).
- `GET /api/v1/admin/audit-logs/` — Inspect security audit logs (Super Admin only).


---

## 9. AI Teacher Endpoints (Part 5 — `/api/v1/ai/`)
All endpoints require authentication, strict ownership verification, backend RBAC, rate limiting, and quota checks. Zero provider secrets are ever returned.

- `POST /api/v1/ai/conversations/` — Create new conversation with context, language, mode, level.
- `GET /api/v1/ai/conversations/` — List/search authenticated user's conversations.
- `PATCH /api/v1/ai/conversations/{id}/` — Rename or update active context/language/mode.
- `DELETE /api/v1/ai/conversations/{id}/` — Delete single conversation (or `DELETE /api/v1/ai/conversations/` for all).
- `POST /api/v1/ai/conversations/{id}/messages/` — Send student message (supports streaming SSE where enabled).
- `POST /api/v1/ai/conversations/{id}/stop/` — Stop active generation stream.
- `POST /api/v1/ai/conversations/{id}/regenerate/` — Regenerate last AI response.
- `POST /api/v1/ai/attachments/image/` — Validate & upload image, trigger OCR/vision job; return confidence + editable text if low.
- `POST /api/v1/ai/attachments/pdf/` — Validate limits & upload PDF, trigger extraction/indexing job.
- `GET /api/v1/ai/jobs/{job_id}/` — Poll attachment/PDF/OCR processing status.
- `POST /api/v1/ai/voice/transcribe/` — Speech-to-text transcription (configurable provider).
- `POST /api/v1/ai/voice/synthesize/` — Text-to-speech playback audio (configurable provider).
- `POST /api/v1/ai/feedback/` — Submit Helpful / Not Helpful / Report Incorrect / Report Inappropriate.
- `GET /api/v1/ai/usage/` — Retrieve user's current plan usage & remaining quotas.
- `GET/POST/PATCH /api/v1/admin/ai/*` — AI Manager / Super Admin controls for providers, models, quotas, costs, errors, feedback, and knowledge sources (audit-logged).


---

## 10. Question Bank & PYQ Endpoints (Part 6 — `/api/v1/questions/`)
- `GET /api/v1/questions/` — Paginated listing, search, and filters (exam, year, subject, chapter, topic, difficulty, category, language, type, unattempted, incorrect, bookmarked).
- `GET /api/v1/questions/{id}/` — Question details with separated source & explanation metadata.
- `POST /api/v1/questions/{id}/attempt/` — Submit answer, evaluate per type rules (numerical tolerance/units, descriptive/unverified flags), record analytics.
- `GET /api/v1/questions/{id}/explanation/` — Retrieve permitted explanation.
- `POST /api/v1/questions/{id}/bookmark/` & `DELETE` — Manage user-owned bookmarks.
- `PUT /api/v1/questions/{id}/note/` — Save/update personal question note.
- `POST /api/v1/questions/{id}/report/` — Report issue (non-destructive; enters review queue).
- `GET /api/v1/questions/history/` — Authenticated user's attempt history & retry incorrect list.
- `GET /api/v1/questions/recommended/` — Context-aware recommended questions with reasons.
- `GET /api/v1/questions/collections/` — Teacher-verified important collections.
- `POST /api/v1/admin/questions/` & `PATCH /api/v1/admin/questions/{id}/` — Create/edit (Content Manager / Super Admin).
- `POST /api/v1/admin/questions/{id}/review/` & `/publish/` — Expert verification & publication (RBAC-enforced).
- `POST /api/v1/admin/questions/generate/` — Trigger AI question generation job (flagged `ai_generated`).
- `POST /api/v1/admin/questions/import/` & `GET /api/v1/admin/questions/import/{job_id}/` — Bulk CSV/XLSX/JSON upload, preview, row-level errors, and import report.


---

## 11. Exam Intelligence & Topic Priority Endpoints (Part 7 — `/api/v1/intelligence/`)
- `GET /api/v1/intelligence/dashboard/` — Exam intelligence dashboard (15 metrics, server-side filters & pagination).
- `GET /api/v1/intelligence/subjects/{id}/` · `/chapters/{id}/` · `/topics/{id}/` — Detailed subject, chapter & topic analysis.
- `GET /api/v1/intelligence/frequencies/` — Transparent topic frequency breakdown (questions / papers / years).
- `GET /api/v1/intelligence/patterns/` — Official vs inferred exam pattern analysis.
- `GET /api/v1/intelligence/compare-years/` — Year-to-year comparison (marks incomplete years explicitly).
- `GET /api/v1/intelligence/priorities/` — Shared exam-oriented priority scores & reasons.
- `GET /api/v1/intelligence/personal-priorities/` — Authenticated student's private personal priorities & actions.
- `GET /api/v1/intelligence/collections/` — Curated important question collections.
- `GET /api/v1/intelligence/recommendations/` — Prioritised exam prep recommendations.
- `GET /api/v1/intelligence/coverage/` — Paper availability, mapping %, missing data & methodology version.
- `POST /api/v1/intelligence/explain/` — Grounded AI explanation citing real analysis records only.
- `GET/POST/PATCH /api/v1/admin/intelligence/*` — Coverage, methodology weights, scoring versions, manual refresh jobs, quality reports & publication (RBAC + audit log).


---

## 12. Mock Test & Exam Simulator Endpoints (Part 8 — `/api/v1/tests/`)
- `GET /api/v1/tests/` — Discover, search & filter mock tests.
- `GET /api/v1/tests/{id}/` & `/instructions/` — Details & pre-start instructions.
- `POST /api/v1/tests/{id}/start/` — Confirm instructions, lock snapshot, record server-authoritative `started_at` & `expires_at`.
- `GET /api/v1/tests/attempts/{attempt_id}/` — Active attempt status, timer sync & question snapshot.
- `POST /api/v1/tests/attempts/{attempt_id}/responses/` — Idempotent answer save / clear / mark for review (rejects after `expires_at`).
- `POST /api/v1/tests/attempts/{attempt_id}/sections/{section_id}/enter/` — Controlled section navigation.
- `POST /api/v1/tests/attempts/{attempt_id}/submit/` — Atomic manual submission (race-safe with auto-submit).
- `GET /api/v1/tests/attempts/{attempt_id}/result/` — Computed result (section/subject/topic breakdown, cohort-guarded rank/percentile).
- `GET /api/v1/tests/attempts/{attempt_id}/review/` — Question-by-question review + Ask AI Teacher context.
- `GET /api/v1/tests/attempts/compare/` — Compare student's own attempts (warns if patterns differ).
- `POST/DELETE /api/v1/tests/{id}/bookmark/` & `GET /api/v1/tests/history/` — Bookmarks & attempt history.
- `GET/POST/PATCH /api/v1/admin/tests/*` — Create, edit, configure sections/scoring, validate, schedule, publish/pause/archive (RBAC + audit).


---

## 13. AI Answer Checker Endpoints (Part 9 — `/api/v1/evaluations/`)
- `POST /api/v1/evaluations/` · `GET /api/v1/evaluations/` (history & filters) · `DELETE /api/v1/evaluations/{id}/`
- `POST /api/v1/evaluations/{id}/submit/typed/` · `/upload-image/` · `/upload-pdf/` · `/question/`
- `POST /api/v1/evaluations/{id}/ocr/` · `GET /api/v1/evaluations/{id}/ocr/` · `PATCH /api/v1/evaluations/{id}/ocr/confirm/`
- `POST /api/v1/evaluations/{id}/match/` (question-answer matching confirmation)
- `POST /api/v1/evaluations/{id}/start/` · `GET /api/v1/evaluations/{id}/status/`
- `GET /api/v1/evaluations/{id}/result/` (estimated marks, disclaimer, rubric breakdown, feedback)
- `POST /api/v1/evaluations/{id}/improved-answer/` (style selection)
- `POST /api/v1/evaluations/{id}/ask-ai-teacher/` (*Understand My Mistake* context bridge)
- `GET /api/v1/evaluations/compare/` (comparable rubrics only)
- `POST /api/v1/evaluations/{id}/report/` (dispute / incorrect evaluation report)
- `GET/POST/PATCH /api/v1/admin/rubrics/*` · `POST /api/v1/admin/evaluations/{id}/human-review/` (RBAC + audit)


---

## 14. Smart Study Planner & Revision Endpoints (Part 10 — `/api/v1/planner/`)
- `POST /api/v1/planner/plans/` · `POST /api/v1/planner/plans/generate-ai/` · `GET /api/v1/planner/plans/current/`
- `GET /api/v1/planner/timetable/daily/` · `/weekly/` · `/roadmap/monthly/`
- `POST /api/v1/planner/tasks/` · `PATCH /api/v1/planner/tasks/{id}/` · `DELETE /api/v1/planner/tasks/{id}/`
- `POST /api/v1/planner/tasks/{id}/reschedule/` · `/complete/` · `/skip/`
- `POST /api/v1/planner/sessions/start/` · `/{id}/pause/` · `/{id}/resume/` · `/{id}/complete/` · `GET /api/v1/planner/sessions/history/`
- `GET /api/v1/planner/progress/` · `GET /api/v1/planner/mastery/` · `GET /api/v1/planner/calendar/`
- `POST /api/v1/planner/revisions/` · `GET /api/v1/planner/revisions/queue/` · `POST /api/v1/planner/revisions/{id}/complete/`
- `POST/GET /api/v1/planner/flashcards/decks/` · `POST/PATCH/DELETE /api/v1/planner/flashcards/{id}/` · `POST /api/v1/planner/flashcards/{id}/review/`
- `PUT /api/v1/planner/preferences/notifications/`
- `POST /api/v1/planner/replan/{change_id}/accept/` · `/reject/`
- `GET /api/v1/planner/plans/{id}/history/` · `POST /api/v1/planner/plans/{id}/restore/{version_id}/`


---

## 15. Student Performance Analytics Endpoints (Part 11 — `/api/v1/analytics/`)
- `GET /api/v1/analytics/dashboard/` · `/overall/` (timezone-aware date range filters)
- `GET /api/v1/analytics/subjects/` · `/chapters/` · `/topics/` · `/mock-tests/` · `/trends/`
- `GET /api/v1/analytics/weaknesses/` · `/mistakes/` · `/insights/` · `/recommendations/`
- `GET /api/v1/analytics/readiness/` · `/confidence/` · `/study-time/` · `/revision/` · `/answer-writing/` · `/learning-profile/`
- `GET/POST/PATCH/DELETE /api/v1/analytics/goals/` · `GET /api/v1/analytics/goals/{id}/progress/`
- `GET /api/v1/analytics/compare/` · `POST /api/v1/analytics/reports/` · `GET /api/v1/analytics/reports/{id}/`
- `GET/PUT /api/v1/analytics/preferences/dashboard/`
- `GET /api/v1/parent/analytics/summary/` · `GET /api/v1/teacher/analytics/summary/` (consent-gated)
- `GET /api/v1/admin/analytics/overview/` (aggregated & anonymised, RBAC + audit)


---

## 16. Current Affairs, Daily News & GK Endpoints (Part 13 — `/api/v1/current-affairs/`)
- `GET /api/v1/current-affairs/dashboard/` · `/latest/` · `/daily/` · `/weekly/` · `/monthly/` · `/bihar/`
- `GET /api/v1/current-affairs/categories/{slug}/` · `/exams/{exam_id}/` · `/search/` · `/schemes/` · `/reports-indexes/`
- `GET /api/v1/current-affairs/articles/{id}/` · `/sources/` · `/summary/` · `/translation/` · `/timeline/`
- `POST/DELETE /api/v1/current-affairs/articles/{id}/bookmark/` · `GET/POST /api/v1/current-affairs/collections/`
- `GET /api/v1/current-affairs/quizzes/` · `POST /api/v1/current-affairs/quizzes/{id}/submit/` · `/results/`
- `POST /api/v1/current-affairs/articles/{id}/flashcard/` · `/notes/` · `/ask-ai-teacher/` · `/report/`
- `GET /api/v1/current-affairs/history/` · `POST /api/v1/current-affairs/pdf/generate/`
- `PUT /api/v1/current-affairs/preferences/notifications/`
- `GET/POST/PATCH /api/v1/admin/current-affairs/*` (create, edit, review, publish, correct, archive, sources, ingestion jobs)


---

## 17. Digital Notes & Personal Library Endpoints (Part 14 — `/api/v1/notes/`)
- `GET/POST /api/v1/notes/` · `GET/PATCH/DELETE /api/v1/notes/{id}/` · `/restore/` · `/archive/` · `/pin/` · `/search/`
- `GET/POST/PATCH/DELETE /api/v1/notes/folders/` · `/tags/` · `/bookmarks/`
- `GET/POST/PATCH/DELETE /api/v1/notes/formulas/` · `/definitions/` · `/vocabulary/` · `/quick-facts/`
- `POST /api/v1/notes/documents/upload/` · `GET /api/v1/notes/documents/{id}/` · `POST /extract/` · `GET /ocr-status/` · `POST /annotations/`
- `POST /api/v1/notes/ai/generate/` · `/summarize/` · `/mind-map/`
- `GET/POST /api/v1/notes/mind-maps/` · `GET /api/v1/notes/{id}/versions/` · `POST /restore/{version_id}/`
- `POST /api/v1/notes/sync/` · `POST /api/v1/notes/export/` · `POST /api/v1/notes/{id}/share/` · `DELETE /share/{share_id}/`
- `POST/GET /api/v1/notes/{id}/revision/`


---

## 18. Video Learning & Live Classes Endpoints (Part 15 — `/api/v1/videos/`, `/api/v1/live-classes/`)
- `GET /api/v1/videos/dashboard/` · `/library/` · `/courses/` · `/courses/{id}/` · `/lectures/{id}/`
- `POST /api/v1/videos/lectures/{id}/playback-token/` (backend access check, expiring signed URL)
- `PUT /api/v1/videos/lectures/{id}/progress/` · `GET /api/v1/videos/continue-watching/`
- `POST/DELETE /api/v1/videos/lectures/{id}/bookmark/` · `GET/POST /api/v1/videos/lectures/{id}/notes/`
- `GET /api/v1/videos/lectures/{id}/transcript/` · `/subtitles/` · `/recommendations/`
- `POST /api/v1/videos/courses/{id}/enroll/` · `GET /api/v1/videos/courses/{id}/access/`
- `GET /api/v1/live-classes/` · `POST /api/v1/live-classes/{id}/register/` · `/join-token/` · `/poll-vote/` · `GET /attendance/` · `/recording/`
- `POST /api/v1/admin/videos/upload-init/` · `GET /api/v1/admin/videos/jobs/{id}/` · `GET/POST/PATCH /api/v1/admin/courses/*` · `/instructors/*` · `/videos/reviews/*`


---

## 19. Community & Doubt Solving Endpoints (Part 16 — `/api/v1/community/`, `/api/v1/doubts/`)
- `GET /api/v1/community/dashboard/` · `/communities/` · `/communities/{id}/` · `POST /join/` · `/leave/`
- `GET/POST/PATCH/DELETE /api/v1/community/posts/` · `/search/` · `POST /comments/` · `/reactions/` · `/bookmark/`
- `POST /api/v1/doubts/` · `/attachments/` · `/solve-ai/` · `/request-teacher/` · `/follow-ups/` · `/accept/` · `/reopen/`
- `POST /api/v1/teacher/doubts/{id}/answer/`
- `GET/POST /api/v1/study-groups/` · `/invite/` · `/members/` · `/activities/`
- `GET/POST /api/v1/messages/` (optional DM, age/request/block gated)
- `POST /api/v1/community/report/` · `/block/` · `/appeals/` · `GET/POST/PATCH /api/v1/admin/moderation/*`


---

## 20. Parent Dashboard, Teacher Portal & Assignment Endpoints (Part 17)
- **Parent (`/api/v1/parent/`):** `dashboard/`, `students/`, `invitations/`, `permissions/`, `reports/`, `reports/export/`, `messages/`
- **Teacher (`/api/v1/teacher/`):** `dashboard/`, `profile/`, `verification/`, `classes/`, `students/`, `doubts/`, `materials/`, `announcements/`, `schedules/`, `analytics/`, `messages/`
- **Assignments (`/api/v1/assignments/`):** `GET/POST /`, `POST /{id}/publish/`, `POST /{id}/submit/`, `POST /{id}/upload/`, `POST /{id}/evaluate/`, `POST /{id}/ai-assist/`, `GET/POST /{id}/feedback/`

---

## 21. Admin Control Center & Operations Endpoints (Part 18 — `/api/v1/admin/`)
- **Auth & RBAC:** `auth/login/`, `auth/mfa-verify/`, `auth/refresh/`, `auth/logout/`, `auth/logout-all/`, `auth/sessions/`, `auth/step-up/`, `auth/password-reset/`, `roles/`, `permissions/`
- **Dashboard & Analytics:** `dashboard/stats/`, `analytics/business/`
- **Users & Verification:** `users/`, `users/{id}/status/`, `verifications/`
- **Content & Catalogue:** `exams/`, `syllabus/`, `questions/`, `content-reviews/`, `current-affairs/`, `courses/`, `instructors/`, `live-classes/`
- **AI Ops:** `ai/providers/`, `ai/models/`, `ai/prompts/`, `ai/usage/`
- **Finance:** `plans/`, `subscriptions/`, `payments/`, `refunds/`, `webhooks/history/`
- **Comms, Mod & Support:** `notifications/templates/`, `notifications/campaigns/`, `moderation/reports/`, `moderation/appeals/`, `support/tickets/`
- **Platform, Security & DR:** `settings/`, `feature-flags/`, `integrations/`, `audit-logs/` (read-only), `security-alerts/`, `system/health/`, `system/jobs/`, `backups/`, `data-requests/`, `bulk/imports/`, `bulk/exports/`
*(All endpoints enforce `AdminSession` + MFA + explicit backend RBAC + pagination + validation + structured error envelopes + correlation ID.)*

---

## 22. Global Search & Smart Discovery Endpoints (Part 19 — `/api/v1/search/`)
- **Student/User Search:** `GET /`, `GET module/{module_name}/`, `GET suggestions/`, `GET filters/`, `GET/DELETE history/`, `DELETE history/{id}/`, `GET/POST/PATCH/DELETE saved/`, `POST/PATCH/DELETE alerts/`, `POST voice/`, `POST image/`
- **Admin Search Ops:** `GET /api/v1/admin/search/analytics/`, `GET/PATCH /api/v1/admin/search/config/`, `POST /api/v1/admin/search/reindex/`
*(Full schemas and error safeguards in `SEARCH_API_DOCUMENTATION.md`.)*

---

## 23. Notification & Communication Endpoints (Part 20 — `/api/v1/notifications/`)
- **User:** `GET /`, `GET {id}/`, `POST {id}/read/`, `POST read-all/`, `DELETE {id}/`, `GET/PATCH preferences/`, `POST/GET devices/`, `PATCH/DELETE devices/{id}/`, `GET/POST/PATCH/DELETE reminders/`
- **Admin (`/api/v1/admin/notifications/`):** `templates/`, `announcements/` (+ `approve/`, `cancel/`), `providers/`, `deliveries/`, `analytics/`, `retry-policies/`
*(Full specs in `NOTIFICATION_API_DOCUMENTATION.md`.)*

---

## 24. Subscription, Billing & Payment Endpoints (Part 21 — `/api/v1/billing/`)
- **Student:** `GET plans/`, `GET plans/{id}/`, `POST coupons/validate/`, `POST orders/`, `POST verify/`, `GET orders/{id}/status/`, `GET subscription/`, `POST subscription/{upgrade|downgrade|renew|cancel-renewal}/`, `GET payments/`, `GET invoices/`, `GET invoices/{id}/download/`, `POST/GET refunds/`, `GET usage/`
- **Webhook:** `POST /api/v1/webhooks/payments/{provider}/` (HMAC verified + idempotent)
- **Admin (`/api/v1/admin/billing/`):** `plans/`, `coupons/`, `transactions/`, `refunds/`, `subscriptions/`, `campaigns/`, `analytics/revenue/`
*(Full specs in `PAYMENT_API_DOCUMENTATION.md`.)*

---

## 25. Cybersecurity, Privacy & Incident Endpoints (Part 22 — `/api/v1/security/`)
- **User:** `GET/DELETE sessions/`, `POST/GET/DELETE mfa/`, `GET/POST/DELETE consents/`, `GET/POST privacy-requests/`, `GET/POST deletion-requests/`
- **Admin (`/api/v1/admin/security/`):** `dashboard/`, `alerts/`, `events/`, `incidents/`, `risk-assessments/`, `audit-logs/` (read-only), `config/`, `provider-refs/` (zero plaintext secrets returned)
*(Full rules in `API_SECURITY_GUIDE.md` & `SECURITY_ARCHITECTURE.md`.)*

---

## 26. Offline Learning, Sync & Download Endpoints (Part 23 — `/api/v1/offline/`)
- `POST downloads/authorize/`, `GET manifests/`, `GET versions/check/`, `POST sync/push/`, `GET sync/pull/`, `POST conflicts/{id}/resolve/`, `POST attempts/submit/`, `GET downloads/status/`, `GET devices/sync-status/`, `POST packages/{id}/revoke/`
*(All authenticated, RBAC/subscription-verified, and idempotent.)*

---

## 27. Help Center & Customer Support Endpoints (Part 24 — `/api/v1/support/`)
- **User:** `GET articles/`, `GET articles/{id}/`, `GET articles/search/`, `POST/GET ai-conversations/`, `POST/GET tickets/`, `GET tickets/{id}/`, `POST tickets/{id}/messages/`, `POST attachments/`, `POST reopen/`, `POST feedback/`, `GET/POST feature-requests/`, `POST feature-requests/{id}/vote/`
- **Agent / Admin (`/api/v1/admin/support/`):** `tickets/` (+ `assign/`, `status/`, `internal-note/`, `escalate/`), `articles/`, `categories/`, `teams/`, `agents/`, `sla-settings/`, `ai-config/`, `analytics/`
*(Full specs in `SUPPORT_API_DOCUMENTATION.md`.)*

---

## 28. Moderation & Trust-and-Safety Endpoints (Part 25 — `/api/v1/moderation/`)
- **User:** `POST reports/`, `GET reports/mine/`, `POST appeals/`, `GET appeals/{id}/`
- **Internal:** `POST check/`, `GET status/{event_id}/`
- **Moderator / Admin (`/api/v1/admin/moderation/`):** `GET cases/`, `GET cases/{id}/`, `POST cases/{id}/decision/`, `POST content/{id}/restrict/`, `POST users/{id}/warn/`, `POST users/{id}/restrict/`, `GET appeals/`, `POST appeals/{id}/review/`, `GET analytics/`
*(Full specs in `MODERATION_API_DOCUMENTATION.md`.)*

---

## 29. Gamification, Rewards, Referral, Affiliate & Leaderboard Endpoints (Part 26 — `/api/v1/rewards/`)
- **Student:** `GET dashboard/`, `GET points/history/`, `GET level/`, `GET achievements/`, `GET badges/`, `GET streaks/`, `GET challenges/`, `POST challenges/{id}/join/`, `GET missions/`, `GET/POST referrals/code/`, `GET referrals/status/`, `GET wallet/`, `POST redeem/`, `GET leaderboards/`
- **Affiliate (`/api/v1/affiliates/`):** `GET dashboard/`, `GET commissions/`, `POST payouts/request/`, `GET payouts/`
- **Admin (`/api/v1/admin/rewards/`):** `point-rules/`, `levels/`, `badges/`, `challenges/`, `referrals/`, `affiliates/`, `commissions/`, `fraud-alerts/`, `payouts/approve/`, `leaderboards/`

---

## 30. Localization & Accessibility Endpoints (Part 27 — `/api/v1/i18n/`)
- **User:** `GET languages/`, `GET availability/`, `GET/PATCH preferences/language/`, `GET/PATCH preferences/accessibility/`, `GET translations/{namespace}/`
- **Admin (`/api/v1/admin/i18n/`):** `languages/`, `keys/`, `translations/`, `localize/`, `reviews/`, `approvals/`, `terminology/`, `quality-reports/`
*(Full specs in `LOCALIZATION_API_DOCUMENTATION.md`.)*

---

## 31. AI Personalization & Adaptive Learning Endpoints (Part 28 — `/api/v1/personalization/`)
- **Student:** `GET/PATCH profile/`, `GET/PATCH journey-stage/`, `GET dashboard/`, `GET recommendations/{questions|topics|videos|revision|mocks}/`, `GET/PATCH study-plan/`, `GET/POST/PATCH goals/`, `POST recommendations/{id}/feedback/`, `GET/PATCH settings/`, `GET/POST consent/`, `POST export/`
- **Admin (`/api/v1/admin/personalization/`):** `rules/`, `models/`, `categories/`, `feature-flags/`, `fairness/`, `feedback/`, `cost/`, `rollback/`
*(Full specs in `PERSONALIZATION_API_DOCUMENTATION.md`.)*
