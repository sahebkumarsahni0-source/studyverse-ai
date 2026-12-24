# STUDYVERSE AI — Security & Privacy Strategy

**Version:** 0.1 (Part 3 — Accounts, Authentication & Privacy)  
**Last Updated:** 2026-12-22

---

## 1. Authentication & Credential Protection
- **Password Hashing:** Django's built-in secure password hashing (Argon2 or PBKDF2); never plaintext, never sent via email.
- **OTP Security:** Cryptographically secure random generation (`secrets`), hashed at rest, short TTL, attempt cap, resend cooldown, per-IP and per-phone rate limits. Zero hardcoded prod OTPs; dev-only test helper strictly gated behind environment flag. Never logged in production.
- **Email & Password Reset Tokens:** High-entropy single-use tokens stored as hashes, expiring automatically, invalidated immediately after use.
- **Google OAuth:** Server-side verification of Google ID token signature, issuer (`iss`), audience (`aud`), and expiry (`exp`). Safe linking prevents silent takeover of unverified existing accounts.

## 2. Session & Token Architecture
- Short-lived access tokens + rotating refresh tokens tracked in `LoginSession` (or HttpOnly Secure SameSite cookies for web + secure device storage on Android).
- CSRF protection enabled where cookie-based sessions apply.
- Immediate revocation support for current device, other devices, and all devices.
- Account status (`SUSPENDED`, `DISABLED`, `TEMPORARILY_LOCKED`, `DELETED_OR_ANONYMISED`) enforced on every authenticated request.

## 3. Anti-Enumeration & Abuse Protection
- Public auth errors never confirm whether an email or phone exists (generic responses for login, forgot password, and OTP send).
- Rate limiting on login, OTP send/verify, email resend, password reset, and registration endpoints.
- Suspicious login detection & audit logging (`SecurityAuditLog`) with sanitised metadata (zero passwords, tokens, or OTPs logged).

## 4. Authorization (Least-Privilege RBAC)
- Never trust frontend/client-supplied roles or user IDs.
- Every API endpoint enforces server-side permission checks against `UserRole` and `Permission`.
- Dedicated isolation for Parents (no passwords, AI chats, private messages, private uploads, or payment credentials), Teachers (assigned subjects only), Finance Admins (no unrelated content admin), AI Managers (no finance access), and Super Admins.

## 5. Privacy, Minors & Data Deletion
- Data minimisation: only collect fields required for exam prep and account security.
- No public exposure of student contact details or private profiles.
- Parent-student linking requires explicit student approval and supports instant revocation.
- Account deletion follows a confirmed waiting/cooling-off workflow and anonymises/deletes personal data while preserving legally required payment and audit records.


---

## 6. AI Teacher Safety, Prompt Injection & Cost Protection (Part 5)
- **Backend-Only Secrets:** AI/OCR/STT/TTS keys live exclusively in backend environment/secret management — never exposed to React web, React Native APK, JS bundles, or Git.
- **Prompt Injection Defense:** Student uploads (images, PDFs, OCR text) and retrieved RAG documents are strictly isolated as untrusted data; they cannot override system instructions or reveal secrets/other users' data.
- **Strict Ownership & Safe Caching:** Every conversation, attachment, and job verifies authenticated user ownership. Cached responses never contain user-specific data or leak across accounts.
- **Academic Integrity:** Blocks assistance for leaked exam papers, impersonation, and live-exam cheating.
- **Cost & Abuse Guards:** Per-plan quotas (`Free`, `Pro`, `Premium`), rate limiting, configurable upload/page/timeout/token caps, and full usage/error logging.
- **Honest Failure & Citations:** Never fabricate citations, book refs, or successful OCR/PDF results.


---

## 7. Mock Test & Exam Simulator Security (Part 8)
- **Server-Authoritative Timing:** `started_at` and `expires_at` originate exclusively from backend UTC clock; device clock manipulation and refreshes cannot extend attempts; API rejects writes past `expires_at`.
- **Backend-Only Scoring & Hidden Answers:** Client-submitted scores are never trusted. Correct answers stay hidden until the permitted post-submission review stage.
- **Atomic Locking & Anti-Tampering:** Idempotent response versioning (`version_seq`) and atomic submission locking prevent duplicate submits and manual/auto-submit race conditions.
- **Cohort Privacy:** Rank/percentile calculations never expose other students' identities, emails, phones, or attempt details.
- **Honest Proctoring Boundary:** Browser-based simulators cannot claim to completely block screenshots or all external cheating.


---

## 8. Answer Checker & Private Upload Security (Part 9)
- **Private Storage:** Uploaded answer sheets & PDFs never use public URLs; served only via authenticated, ownership-verified access control.
- **Upload Hardening:** Strict MIME/extension validation, size/page/rate limits, checksum/idempotency, malware scanning where supported, temp file cleanup, retention & deletion workflows.
- **Prompt Injection Defense:** Handwritten/OCR text & PDF contents are treated strictly as untrusted data and cannot override evaluation system instructions or rubrics.
- **Review Privacy:** Authorized human review is RBAC-gated and fully audit-logged; original AI output is never silently overwritten.


---

## 9. Study Planner Security & Privacy (Part 10)
- Strict ownership checks prevent accessing another student's plans, tasks, sessions, notes, or flashcards.
- Server-side validation of session active duration and linked task completion (never trust client-submitted completion flags or elapsed time blindly).
- Private notes stay private unless explicitly shared; parent/teacher access strictly follows Part 3 consent model with audit logs.
- Notification permissions, quiet hours, and daily caps enforced before sending any reminder.


---

## 10. Performance Analytics & Report Security (Part 11)
- Strict per-user isolation on all metrics, insights, goals, trends, and PDF reports (private authenticated downloads, never public URLs).
- Analytics APIs never expose AI conversation history, private notes, or uploaded answer sheets.
- Parent/Teacher summaries strictly follow Part 3 consent model; Admin views are aggregated and anonymised with audit logs for sensitive operational access.


---

## 11. Current Affairs Security & Copyright (Part 13)
- Ingestion/provider credentials remain backend-only.
- Imported news articles & RSS feeds are treated as untrusted data (prompt-injection hardened before AI summarization/Teacher chat).
- Strict copyright & licensing verification — no unauthorized scraping or full copyrighted article reproduction; source attribution preserved.


---

## 12. Digital Notes & Personal Library Security (Part 14)
- Strict private-by-default ownership; no public URLs for uploaded documents or exported backups.
- File signature (magic-byte) validation, malware scanning where supported, encryption in transit & at rest, expiring authorized access.
- Safe XSS-resistant rich-text rendering; prompt-injection defense treating uploaded docs as untrusted data.
- Sharing requires explicit action (`Private`/`View`/`Comment`/`Edit` + expiry/revoke/audit); admins/parents/teachers have zero unrestricted access to private notes.
- Private notes are never used for AI model training without explicit, valid consent.


---

## 13. Video Learning & Live Class Security (Part 15)
- Backend-verified enrollment guards all paid playback URLs, course materials, live join links, and restricted recordings (never frontend-only).
- Expiring signed playback URLs & private storage; zero streaming-provider credentials exposed to clients.
- Consent-based recording with clear participant notice; instructor consent before voice/likeness transformations; copyright licence verification & takedown process.
- Imported transcripts/lecture docs treated as untrusted data (prompt-injection hardened).
- Live class moderation, reporting, and audit logs for removals/attendance overrides.


---

## 14. Community, Doubt Solving & Child Safety Security (Part 16)
- Strict anti-IDOR backend enforcement on private questions, attachments, private groups, and messages.
- Optional direct messaging strictly prohibits unrestricted communication between minors and unknown adults; supports requests, blocking, reporting, and rate limits.
- XSS-safe rich text, upload validation/malware scan, reporter privacy, AI-assisted moderation with human review/appeals, and full moderation audit trails.


---

## 15. Parent, Teacher & Assignment Security (Part 17)
- Parent access strictly requires verified student-approved `ParentStudentConnection` + granular `ParentPermission`; never overrides student privacy for chats/notes/DMs/docs/credentials.
- Teacher anti-IDOR checks restrict all queries, assignments, announcements, and live classes strictly to authorised assigned classes/students.
- AI-assisted grading suggestions never finalize official teacher grades without human review; grading edits & connection changes are audit-logged.

---

## 16. Admin Control Center Security & Privacy Boundaries (Part 18)
- Separate admin authentication surface with mandatory MFA, short session TTL, remote revocation, lockout, suspicious-login alerts, and step-up verification for high-risk actions.
- 12 least-privilege RBAC roles enforced strictly on every backend API; zero self-escalation; hidden UI buttons never replace server-side authorization.
- Append-only `AdminAuditLog` (zero edit/delete APIs); zero secrets/card numbers/OTPs/private user content in logs, health checks, or frontend payloads.
- Private student AI conversations, personal notes, DMs, and uploaded docs remain excluded from routine admin browsing; lawful safety/support exceptions require authorization, case reference, reason, and audit trail.
- Emergency lockdown/session revocation/break-glass access require post-incident review.

---

## 17. Global Search Security & Privacy (Part 19)
- Pre-return backend authorization on every search and autocomplete query; zero restricted title/snippet leaks in suggestions or Redis cache (permission-segmented cache keys).
- Parameterized queries (SQLi prevention), XSS-safe snippets, validated voice/image uploads, private per-user `RecentSearch`, redacted operational logs, and aggregated-only search analytics.

---

## 18. Notification & Communication Security (Part 20)
- Zero passwords, OTPs, payment credentials, raw tokens, or private documents in push payloads or notification logs.
- Secure device token storage with logout & deletion invalidation; backend-only provider credentials; template escaping against HTML/template injection.
- Deep-link re-authorization on open; idempotency keys against duplicate security/payment alerts; DLT/consent compliance for Indian SMS; Part 17 parent privacy strictly enforced.

---

## 19. Subscription, Payment & Billing Security (Part 21)
- Backend-only price/tax/coupon calculation, cryptographic signature verification, amount/currency/order matching, and subscription activation.
- HMAC-verified idempotent webhooks; zero raw card numbers, CVVs, UPI PINs, or banking passwords stored or logged.
- `Finance Admin` / `Super Admin` RBAC + step-up MFA + immutable audit logs for refunds; private invoice downloads; push-notification redaction; pre-launch legal review for RBI/NPCI/GST/DPDP/wallet/auto-renewal compliance.

---

## 20. Defence-in-Depth Consolidation, Anti-Fraud & Incident Response (Part 22)
- Full 11-layer security blueprint documented in `SECURITY_ARCHITECTURE.md`, `CYBERSECURITY_POLICY.md`, `DATA_PROTECTION_POLICY.md`, `PRIVACY_AND_CONSENT_SPECIFICATION.md`, `AI_SECURITY_GUIDE.md`, `API_SECURITY_GUIDE.md`, `INCIDENT_RESPONSE_PLAN.md`, `BACKUP_AND_DISASTER_RECOVERY.md`, `SECURITY_TESTING_PLAN.md`, and `THIRD_PARTY_SECURITY_REVIEW.md`.
- Anti-fraud checks require human review & appeal (never auto-punish solely on uncertain risk score); supply-chain lockfiles/scans & secret scanning required before release; OWASP ASVS/MASVS verification planned prior to production claims.

---

## 21. Offline Learning & Local Storage Security (Part 23)
- Integrity checksums, signed manifests, license/DRM & subscription-expiry enforcement; zero permanent-access promises on licensed content.
- Encrypted local sensitive records, account-level isolation across devices, token protection, and safe logout/deletion cleanup with explicit warning before deleting unsynced user drafts.

---

## 22. Help Center & Customer Support Security (Part 24)
- Strict ticket ownership & attachment ACL; `is_internal` staff notes stripped from all user-facing responses; financial/security tickets gated to authorized roles.
- AI Support Assistant never requests passwords/UPI PIN/CVV/unnecessary OTPs or invents account/payment statuses; safe diagnostics previewed before submission.

---

## 23. Trust, Safety, Moderation & Minor Protection (Part 25)
- Hybrid AI + human review (zero auto-punishment solely on uncertain AI predictions); academic accuracy separated from abuse moderation.
- Specialist CSAM/CSE isolation & lawful reporting; restricted encrypted evidence ACL (zero public URLs); reporter confidentiality; zero unrestricted admin browsing of private DMs.

---

## 24. Rewards, Referral, Affiliate & Leaderboard Security (Part 26)
- Immutable monetary ledger (`RewardLedger`), separate Affiliate role (never exposes student phone numbers or academic records), encrypted payout/bank details, step-up MFA & audit trail on payouts.
- Risk-scored fraud detection with manual review (never auto-bans shared legitimate devices/networks); privacy opt-out on leaderboards (minor defaults) & PII-free share cards; Indian tax/regulatory review prior to cash payouts.

---

## 25. Translation & Localization Privacy (Part 27)
- Zero transmission of private student chats or personal documents to external translation providers without legal basis & consent; backend-only provider credentials; RBAC-gated admin localization with audit logs.

---

## 26. Personalization Privacy & Consent (Part 28)
- Purpose-limited `StudentLearningProfile`; zero sensitive-attribute inference; zero sharing with peers/advertisers; student disable/export/delete controls; model/rule changes audited; AI models cannot alter billing, restrictions, or exam rules.
