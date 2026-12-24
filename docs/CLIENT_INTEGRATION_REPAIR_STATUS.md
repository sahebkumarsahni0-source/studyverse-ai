# Client Integration Repair Status — 23 December 2026

This file is a source-level status report, not a release certificate. Only checks actually executed in the current environment are marked as passed.

## Current source changes

### Web
- Part B–F workspace calls real diagnostic, planner, revision, official question, analytics, recommendation and report APIs.
- Diagnostic is now a real one-question-at-a-time flow: the backend selects published current-syllabus questions, returns no answer key, checks submitted answers server-side, adapts difficulty, persists results and returns a report.
- CBT uses published mock-test templates, server-created attempts, backend scoring and attempt recovery.
- AI Teacher uses backend one-question teaching sessions and explanations.
- Admin Control Center reads provider registry/configuration, health, exams, verification queue, users, payment ledger, feature flags and Knowledge DB records from the backend.
- Admin actions added for provider configuration/test/enable/disable, free-tier quota management with paid-provider lock, user account state, feature flags, source enable/disable, exam creation, syllabus approval, Knowledge DB draft creation/editing, PDF extracted-question review/publish and question verification.
- New provider configurations remain disabled until explicitly enabled. Payment status is read-only in Admin UI; verified gateway webhooks remain the only payment-state authority.
- Old UI shell, route structure and existing page components are retained; new flows were integrated into the existing pages rather than replacing the application design.

### Android
- Mock tests use published backend templates, server-side attempts and scoring.
- Planner now loads real today or weekly plans and sends task completion to the backend.
- Part B diagnostic screen uses published backend questions and server-side answer validation/scoring.
- Weekly planner tab fetches real weekly plans; performance screen loads dashboard/recommendations and creates/reads saved reports.
- AI Teacher has the backend guided teaching-session flow.
- Performance screen loads live dashboard/recommendations and can request weekly/monthly reports.
- Referral screen reads the actual referral code and wallet from the backend; hardcoded guaranteed reward claims were removed.
- Offline login no longer offers a demo bypass.

### Backend
- Admin APIs added for secret-free user listing, audited user-state changes, read-only payment ledger, and audited feature-flag changes.
- Non-active account states are blocked from login; superuser account state changes also update the Django active flag.
- Diagnostic scoring no longer trusts a client-supplied correctness boolean or client-supplied subject/chapter metadata.
- Added regression tests for diagnostic source integrity, server-side scoring, account state and Admin Control Center APIs.

## Checks actually performed

- `python -m compileall -q backend` — passed (syntax only).
- TypeScript `transpileModule` syntax checks for edited Web/Android files — passed (syntax only).
- `tsc --noEmit` — blocked by missing React and React type packages; resulting JSX/type errors cannot be treated as source-level build failures or successes until dependencies are installed.
- Django tests — not run because Django and Django REST Framework are not installed in this environment.
- Vite production build — not run because npm dependencies are not installed.
- Android APK build — not run because node modules, a usable Gradle wrapper/Android SDK build environment are not available here.

## Still incomplete

1. Android feature parity is not complete for all Web workflows; Android still needs full descriptive-answer/OCR assessment, syllabus/PYQ browsing, admin tools, and fuller chart/report presentation.
2. Admin PDF manager still needs secure PDF upload/storage, OCR job start/retry, extracted-question review and publish workflow in the UI.
3. Admin Content workflow still needs candidate promotion with topic mapping and complete source/document ingestion job management.
4. Admin syllabus management still needs version creation/editing and full syllabus tree authoring; the current UI supports exam creation and approval of existing versions only.
5. Admin provider management still needs full secret rotation, fallback priority editing, deletion/archive, per-module mapping and quota editing workflows.
6. Admin settings currently expose feature flags, not every platform setting, notification policy, quota, environment and security control described in the specifications.
7. Payments UI is read-only. Gateway checkout, verified webhooks, subscriptions, invoices, refunds, payouts and reconciliation still require provider configuration and end-to-end implementation/testing.
8. Live email/SMS/push delivery and FCM device registration need production provider setup and testing.
9. Full authentication/session persistence on physical Android devices, CORS/CSRF/token strategy, backup/restore, PostgreSQL/pgvector, Redis/Celery, concurrency/load tests and security review remain unverified.
10. Verified official exam data, syllabus versions, PYQs, question banks and published mock-test templates must be imported/reviewed before students can see those real records. Empty database states are intentional and must not be filled with fake content.

## Release decision

**Not production-ready.** Source-level repairs are in place, but Django tests, full Web build, Android APK build, live infrastructure tests and the outstanding workflows above must pass before release. Do not remove provenance, permission, empty-state or payment verification safeguards to make the product appear populated.

## Independent Verification Update (2026-12-23)

- **`python3 manage.py check`:** **0 issues** (0 silenced)
- **`python3 manage.py test --verbosity=1`:** **111/111 PASS** (`44.944s`, 0 failures, 0 errors, 0 skipped)
- **Added & Tested:**
  - `POST /api/v1/answer-checker/submissions/<uuid:pk>/evaluate/` (`apps/answer_checker/views.py`, `urls.py`, `tests.py`) — OCR confidence gate (`< 0.75` refuses to guess marks), deterministic rubric evaluation, `RubricEvaluation` persistence, cross-student `404` isolation.
  - `android/src/api/client.ts` — added `examSyllabus`, `verifiedPYQs`, `teachingSessionHint`, `teachingSessionHistory`, `evaluateDescriptive`, `evaluateAnswerSubmission` for parity with Web API client.
- **Confirmed Pending Outside Sandbox:**
  - PostgreSQL (`psql`/`pg_isready` not installed in sandbox) & `pgvector` multi-worker concurrency tests.
  - Web `npm install && npm run build` (`node_modules` not present in sandbox).
  - Android Gradle / APK build (`gradle` / Android SDK not installed in sandbox).
  - Live external credentials (Gemini, Google Search, FCM, SMS, RazorpayX).
