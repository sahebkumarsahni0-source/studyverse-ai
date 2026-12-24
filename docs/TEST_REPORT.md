# STUDYVERSE AI — Test Report & Planned Test Matrix

**Version:** 0.1 (Part 3 — Planned Account & Auth Tests)  
**Last Updated:** 2026-12-22  
**Execution Status:** **0 tests executed** (no code written yet).

---

## Planned Account & Authentication Test Cases

### Positive Flows
- [ ] Student email registration + verification link
- [ ] Student phone registration + valid OTP verification (dev test mode before live SMS)
- [ ] Google OAuth login (new user creation + verified linking)
- [ ] Email/phone + password login
- [ ] Password set, change, forgot, and single-use reset flow
- [ ] 12-step onboarding (including skipping optional fields & govt-exam-only flow)
- [ ] Multiple isolated exam profiles per student (switching does not delete or mix data)
- [ ] Parent invitation → student approval → read-only progress access → revoke
- [ ] Multiple active device sessions + logout current / others / all

### Negative & Security Flows
- [ ] Duplicate email / phone registration handling (no enumeration leakage)
- [ ] Expired OTP, incorrect OTP, max attempts reached, resend rate limit
- [ ] Expired or reused email verification link
- [ ] Forged/invalid-audience Google ID token rejection
- [ ] Invalid login credentials (generic non-enumerating message + rate limit)
- [ ] Expired / reused password reset token
- [ ] Expired session / revoked refresh token rejection
- [ ] Parent blocked from student password, private AI chats, private messages, private uploads, payment credentials
- [ ] Teacher / Subject Expert blocked from finance settings and unrestricted student records
- [ ] Role escalation attempt via forged client-side role payload
- [ ] Suspended / locked / disabled account blocked from restricted features
- [ ] Account deletion request, grace-period cancel, and anonymisation preserving payment/audit records


---

## Planned AI Teacher Tests (Part 5 — 0 Executed)
- [ ] 1. New conversation creation & context binding
- [ ] 2. Conversation history listing, search, rename, delete
- [ ] 3. Conversation ownership isolation (cross-user access denied)
- [ ] 4. Text questions (Teach, Explain, Solve, Practice, Revision modes)
- [ ] 5. Hindi questions & strict Hindi response integrity
- [ ] 6. English questions & strict English response integrity
- [ ] 7. Hinglish / mixed-language understanding & language switching
- [ ] 8. Context-aware teaching (exam/class/board/subject/chapter/topic)
- [ ] 9. Follow-up question continuity without mixing unrelated chats
- [ ] 10. Mathematical 8-step solutions & computational checks
- [ ] 11. Image uploads (type/size validation & secure storage)
- [ ] 12. OCR low-confidence confirmation & OCR failure handling
- [ ] 13. PDF uploads (size/page/time/storage/token limits)
- [ ] 14. PDF extraction & scanned PDF failure reporting
- [ ] 15. Voice transcription (STT configurable provider)
- [ ] 16. Voice playback (TTS play/pause/resume/stop)
- [ ] 17. AI provider unavailable handling
- [ ] 18. Request timeout & retry behaviour
- [ ] 19. Usage limits & plan quota enforcement (`Free`/`Pro`/`Premium`)
- [ ] 20. User privacy & private file access checks
- [ ] 21. Prompt injection resistance (malicious PDF/text inputs)
- [ ] 22. Feedback submission & incorrect/inappropriate reporting
- [ ] 23. Admin/AI Manager permissions & audit trail
- [ ] 24. Mobile & desktop responsiveness of all 17 AI Teacher controls


---

## Planned Question Bank & PYQ Tests (Part 6 — 0 Executed)
- [ ] 1. Question creation & validation · [ ] 2. Question editing & version history
- [ ] 3. Question detail retrieval · [ ] 4. Full-text search
- [ ] 5. Multi-attribute filters · [ ] 6. Pagination enforcement (no full-table dumps)
- [ ] 7. PYQ source metadata & incomplete-metadata flags · [ ] 8. Category separation (PYQ vs Teacher vs AI)
- [ ] 9. MCQ / Multi-select answer checking · [ ] 10. Numerical tolerance & unit checking
- [ ] 11. Descriptive & unverified-key handling · [ ] 12. Multi-topic mapping
- [ ] 13. Syllabus version isolation · [ ] 14. Duplicate detection & merge/reject
- [ ] 15. AI question generation & origin tagging · [ ] 16. Expert review workflow
- [ ] 17. Publication RBAC permissions · [ ] 18. Bookmarks CRUD & ownership
- [ ] 19. Student attempts & accuracy tracking · [ ] 20. Student attempt privacy
- [ ] 21. Question reporting workflow · [ ] 22. Bulk import validation & row-level errors
- [ ] 23. Large-DB query performance & indexing · [ ] 24. API authorization checks


---

## Planned Exam Intelligence & Priority Tests (Part 7 — 0 Executed)
- [ ] 1. Historical question aggregation · [ ] 2. Paper coverage calculation
- [ ] 3. Topic frequency (questions vs papers vs years) · [ ] 4. Multi-topic mapping integrity
- [ ] 5. Syllabus version compatibility · [ ] 6. Exam-oriented priority calculation
- [ ] 7. Personal priority calculation · [ ] 8. Missing historical data handling
- [ ] 9. Incomplete paper coverage warning · [ ] 10. Year comparison (no missing-as-zero)
- [ ] 11. Trend analysis & sparse-data guard · [ ] 12. AI-generated question labelling
- [ ] 13. Grounded AI explanation (zero invented stats) · [ ] 14. Recommendation prioritisation
- [ ] 15. Admin scoring permissions & audit · [ ] 16. Analysis versioning preservation
- [ ] 17. Background recalculation jobs (no partial reads) · [ ] 18. Safe cache invalidation
- [ ] 19. Student private performance isolation · [ ] 20. Mobile analytics & chart accessibility
- [ ] 21. Large dataset aggregation performance · [ ] 22. Incorrect analysis report & correction


---

## Planned Mock Test & Exam Simulator Tests (Part 8 — 0 Executed)
- [ ] 1. Test creation · [ ] 2. Pre-publish validation & publication · [ ] 3. Instructions confirmation
- [ ] 4. Test start & snapshot lock · [ ] 5. Timer accuracy · [ ] 6. Server-side expiry rejection
- [ ] 7. Answer saving · [ ] 8. Background auto-save & ack · [ ] 9. Network failure handling
- [ ] 10. Refresh/restart answer recovery · [ ] 11. Question navigation · [ ] 12. Mark for review status
- [ ] 13. Clear response · [ ] 14. Section navigation & timing rules · [ ] 15. Negative marking
- [ ] 16. Decimal precision scoring · [ ] 17. Partial marking · [ ] 18. Manual submission confirm & lock
- [ ] 19. Automatic submission on expiry · [ ] 20. Duplicate / race submission guard · [ ] 21. Result calculation (incl. zero-attempt)
- [ ] 22. Detailed answer review · [ ] 23. Test history · [ ] 24. Retake creates new attempt
- [ ] 25. Attempt versioning immutability · [ ] 26. Answer-key correction audit · [ ] 27. Rank calculation & ties
- [ ] 28. Percentile & small-cohort guard · [ ] 29. Student data isolation · [ ] 30. AI performance analysis grounded
- [ ] 31. Admin RBAC permissions · [ ] 32. Concurrent attempts load · [ ] 33. Mobile responsiveness
- [ ] 34. Accessibility · [ ] 35. Large-scale performance


---

## Planned Answer Checker & Handwritten Eval Tests (Part 9 — 0 Executed)
- [ ] 1. Typed answer · [ ] 2. Handwritten image upload · [ ] 3. Hindi OCR · [ ] 4. English OCR · [ ] 5. Mixed OCR
- [ ] 6. Multi-page processing · [ ] 7. Page ordering · [ ] 8. Image rotation · [ ] 9. OCR confidence flags
- [ ] 10. Manual text correction · [ ] 11. Q-A matching · [ ] 12. Missing question handling
- [ ] 13. Math evaluation · [ ] 14. Science evaluation · [ ] 15. Hindi evaluation · [ ] 16. English evaluation
- [ ] 17. Rubric calculation · [ ] 18. Marks estimation + disclaimer · [ ] 19. Low-confidence handling
- [ ] 20. Improved answer (5 styles) · [ ] 21. Mistake detection · [ ] 22. Evaluation history
- [ ] 23. Re-evaluation (non-destructive) · [ ] 24. Human review preserves AI result
- [ ] 25. AI Teacher integration · [ ] 26. Mock Test integration · [ ] 27. Question Bank integration
- [ ] 28. File access security · [ ] 29. User isolation · [ ] 30. Usage limits
- [ ] 31. Provider failures · [ ] 32. Retry & idempotency · [ ] 33. Admin RBAC
- [ ] 34. Mobile responsiveness · [ ] 35. Large PDF handling


---

## Planned Study Planner & Revision Tests (Part 10 — 42 Planned, 0 Executed)
- [ ] Study plan create / AI generate / exam date / missing date / passed exam / syllabus mapping
- [ ] Daily / weekly / monthly generation / availability / no overlaps / breaks / task priority
- [ ] Session start / pause / resume / active-time calc / complete / duplicate-session guard
- [ ] Missed tasks / adaptive replanning / plan versioning & restore
- [ ] Spaced repetition / revision queue / flashcard CRUD & recall / mastery indicators / AI revision recs
- [ ] Multi-exam planning / calendar ops / notification prefs / quiet hours
- [ ] Offline sync & conflict resolution / student isolation / parent & teacher perms / admin perms
- [ ] AI provider failure / background retry idempotency / mobile responsiveness / accessibility / large-scale perf


---

## Planned Student Performance Analytics Tests (Part 11 — 38 Planned, 0 Executed)
- [ ] Overall perf / accuracy / negative & partial marking / unanswered Qs
- [ ] Subject / chapter / topic / mock-test / trend calculations
- [ ] Weakness detection / mistake analysis / AI insight validation / recommendations
- [ ] Readiness calculation / confidence thresholds / study-time / paused-session exclusion
- [ ] Revision analytics / answer-writing analytics / goal tracking / compatible comparisons
- [ ] Multi-exam separation / dashboard customization / PDF report generation
- [ ] Student isolation / parent, teacher & admin permissions / cache invalidation / background aggregation
- [ ] AI failure / missing data / invalidated Qs / large datasets / mobile / accessibility / API perf


---

## Planned Expanded Question Bank & Smart Practice Tests (Part 12 — 38 Planned, 0 Executed)
- [ ] Question CRUD & versioning · [ ] PYQ source metadata · [ ] Verification workflow & publishing perms
- [ ] MCQ single/multi · [ ] Numerical · [ ] Descriptive · [ ] Math notation · [ ] Hindi / English / Hinglish
- [ ] Search & filters · [ ] Topic / Chapter / PYQ / Timed practice · [ ] Answer submit & negative marking
- [ ] Bookmarks · [ ] Personal collections · [ ] Mistake Notebook
- [ ] AI generation & validation · [ ] Duplicate detection · [ ] Translation management · [ ] Question reporting
- [ ] Bulk import & export · [ ] Copyright metadata · [ ] Question analytics
- [ ] Student isolation · [ ] Admin & Subject Expert perms · [ ] API performance · [ ] Mobile responsiveness


---

## Planned Current Affairs & GK Tests (Part 13 — 38 Planned, 0 Executed)
- [ ] Ingestion / source metadata / pub & event dates / categories / exam mapping
- [ ] AI summary & factual validation / Hindi, English, Hinglish / Bihar Special / Schemes / Reports & rankings
- [ ] Duplicate detection / daily, weekly & monthly compilations / daily quiz & scoring / AI labelling
- [ ] Flashcard & revision integration / search & filters / personalization / bookmarks / offline cache
- [ ] Notifications / PDF generation / editorial workflow / fact-checking / corrections / outdated detection
- [ ] Copyright controls / prompt injection / student isolation / admin RBAC / API perf


---

## Planned Digital Notes & Personal Library Tests (Part 14 — 42 Planned, 0 Executed)
- [ ] CRUD / auto-save / versions / restore / rich text / formula rendering / handwriting / drawing
- [ ] Folders / mapping / Formula Book / Definitions / Vocabulary / Quick Revision
- [ ] File upload / signature validation / OCR / PDF reader / annotations
- [ ] AI notes / summaries / mind maps / search & filters / bookmarks / archive & restore
- [ ] Offline access / sync / conflict resolution / export & print / sharing & revoke
- [ ] Revision integration / student isolation / private docs / admin perms / prompt injection / storage quota
- [ ] Mobile responsiveness / accessibility / large-doc processing / API performance


---

## Planned Video Learning & Live Classes Tests (Part 15 — 42 Planned, 0 Executed)
- [ ] Video library / course CRUD / lecture CRUD / upload / file validation / processing / thumbnails
- [ ] Playback auth / quality select / speed / resume / progress sync / bookmarks / timestamp notes
- [ ] Transcripts / subtitles / multilingual / enrollment / paid access / subscription expiry
- [ ] Live scheduling / timezone conversion / registration / join auth / attendance / reconnect
- [ ] Chat moderation / polls / recording consent / recording access / offline download perms
- [ ] Copyright workflow / instructor & admin perms / AI Teacher integration / recommendations
- [ ] Student isolation / mobile responsiveness / streaming error recovery / accessibility / API perf


---

## Planned Community & Doubt Solving Tests (Part 16 — 42 Planned, 0 Executed)
- [ ] Doubt create / text / image / OCR / PDF / AI solve & label / teacher assign & answer / follow-up / status / reopen
- [ ] Community CRUD / join / leave / posts / comments / reactions / accepted & teacher-reviewed / search / private visibility
- [ ] Study groups / invites / membership perms / optional DM perms / user blocking / reporting
- [ ] AI & human moderation / appeals / notifications / spam / rate limits / attachment security
- [ ] Child safety / student isolation / admin & moderator perms / API perf / mobile / privacy & deletion


---

## Planned Parent, Teacher & Assignment Tests (Part 17 — 42 Planned, 0 Executed)
- [ ] Parent register / invite / approve / reject / revoke / multi-student / perms / private data block / dashboard / reports / export
- [ ] Teacher register / verify / dashboard / class ACL / student assignment / material perms / announcements / live integration / analytics
- [ ] Assignment CRUD / publish / submit / duplicate guard / late & timezone / upload security / evaluate / rubric / AI assist / feedback / resubmit
- [ ] Doubt mgmt / parent-teacher comms / RBAC / isolation / notifications / revocation / audit logs / mobile / API security / perf

## Planned Admin Control Center & Operations Tests (Part 18 — 44 Planned, 0 Executed)
- [ ] Admin login / MFA / session expiry / role permissions / permission escalation prevention
- [ ] User search / suspension / account recovery / deletion requests / teacher verification
- [ ] Exam catalogue / syllabus versioning / question mgmt / PYQ provenance / content approval / Current Affairs / video & live mgmt
- [ ] AI provider config / prompt versioning / AI usage tracking / payment reconciliation / refund permissions / subscription mgmt
- [ ] Notification templates / delivery status / community moderation / appeals / support tickets / feature flags / integration health
- [ ] Audit log integrity / security alerts / background jobs / backup & restore / data export & deletion / bulk import validation
- [ ] Admin dashboard analytics / sensitive-data access control / mobile responsiveness / accessibility / API security / cross-module permissions

## Planned Global Search & Discovery Tests (Part 19 — 33 Planned, 0 Executed)
- [ ] Exact / partial / Hindi / English / Hinglish / Unicode / spelling variations / autocomplete / suggestions (no private leaks)
- [ ] Filters / sorting / pagination / semantic search (`pgvector`) / intent detection / personalized ranking / voice & image search / OCR confirm
- [ ] History / saved searches / alerts / index sync / deleted & retired exclusion / subscription & private access / RBAC
- [ ] Search analytics / cache isolation / perf / mobile responsiveness / accessibility / API security

## Planned Notification & Communication Tests (Part 20 — 25 Planned, 0 Executed)
- [ ] In-app create / read / unread / mark all / delete / preview ACL / Android FCM / invalid token / logout invalidation / web push prompt
- [ ] Email & SMS (DLT/Indian number) / preferences / quiet hours / timezone & DST / scheduled reminders / idempotency / retry & DLQ
- [ ] Deep-link auth / subscription gating / parent privacy / teacher & admin RBAC / approval workflow / deletion cleanup / security / perf & a11y

## Planned Subscription & Payment Tests (Part 21 — 24 Planned, 0 Executed)
- [ ] Plan CRUD / pricing / exact tax (`Decimal`/paise) / order creation / backend verification / invalid signature / duplicate webhook idempotency
- [ ] Timeout / pending reconciliation / activation / failure / renewal & expiry / upgrade & downgrade proration / cancel renewal / refunds
- [ ] Coupons / verified referrals / backend usage quotas / sequential invoice PDF / Finance RBAC / collected vs. pending revenue / security / mobile & desktop checkout

## Planned Cybersecurity, Privacy & Anti-Fraud Tests (Part 22 — 24 Planned, 0 Executed)
- [ ] Unit/API authz / IDOR / teacher-parent boundaries / admin RBAC & escalation / Argon2id & OTP / MFA & step-up / session revocation
- [ ] Magic-byte uploads / signed URL expiry / SQLi/XSS/CSRF/SSRF/mass-assignment / AI prompt-injection & RAG isolation / AI chat privacy
- [ ] Payment signatures & webhooks / anti-fraud & coupon abuse / child consent / TLS & secret scan / audit immutability / SAST/DAST/deps / DR drill / rate limit / OWASP MASVS

## Planned Offline Learning & Sync Tests (Part 23 — 23 Planned, 0 Executed)
- [ ] Offline startup / local notes & unsynced guard / local-only search / question downloads & labels / interrupted & resumed downloads / checksum
- [ ] Offline practice / mock simulation vs. live exam rules / autosave / incremental sync / idempotency / conflict resolution / multi-device isolation
- [ ] Storage cleanup / subscription expiry / logout & deletion cleanup / real network drops / OS background limits / local security / perf / Android & web compat

## Planned Help Center & Customer Support Tests (Part 24 — 20 Planned, 0 Executed)
- [ ] Help article search (HI/EN/Hinglish) / AI RAG & guardrails / ticket creation & safe diagnostics / ownership isolation / attachment validation
- [ ] Auto/manual assignment / internal note privacy / 10 statuses / escalation & reopen / SLA calculations / payment & refund support
- [ ] Redacted notifications / feedback integrity / role & admin perms / security & rate limits / AI cost caps / mobile & desktop a11y

## Planned Trust, Safety & Moderation Tests (Part 25 — 22 Planned, 0 Executed)
- [ ] HI/EN/Hinglish & context-sensitive text / image / video (frame+OCR+transcript) / audio / prompt injection / spam / phishing
- [ ] Child-safety isolation / community & DM reporting / false positives & negatives / human review / independent appeals & restoration
- [ ] Account restrictions / encrypted evidence ACL / moderator RBAC / audit logging / async queue perf (synthetic safe test data only)

## Planned Gamification, Referral, Affiliate & Leaderboard Tests (Part 26 — 21 Planned, 0 Executed)
- [ ] Point calc / duplicate guard / level progression / badge verification / streak & timezone / challenges / personalized missions
- [ ] Referral attribution / self-referral block / fraud alerts / affiliate commission / refund clawback / wallet ledger separation / redemption
- [ ] Payout approval & failure / leaderboard fairness & privacy opt-out / admin RBAC / concurrent transaction integrity

## Planned Localization & Accessibility Tests (Part 27 — 19 Planned, 0 Executed)
- [ ] HI/EN/Hinglish & regional script rendering / Unicode / placeholders / formula preservation / search transliteration / lang switch & offline
- [ ] Screen readers / keyboard nav / contrast / font scaling & expansion / reduced motion / mock test a11y / notification translations / approval flow / real-device checks

## Planned Personalization & Adaptive Learning Tests (Part 28 — 21 Planned, 0 Executed)
- [ ] Cold-start / incomplete data / multi-exam / weak & strength detection / difficulty guard / revision & mock recs / AI Teacher context
- [ ] Study-plan approval / language & a11y preserved / explanations / feedback / privacy controls / disabled personalization / deletion
- [ ] Model failure fallback / fairness checks / API isolation / batch perf
