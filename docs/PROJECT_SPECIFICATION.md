# STUDYVERSE AI — Project Specification

**Version:** 0.2 (Part 2 Incorporated — Pre-Architecture)  
**Last Updated:** 2026-12-22  
**Status:** Draft — Awaiting remaining specification parts and architecture approval. No code written yet.

---

## 1. Product Identity & Vision

- **Official Product Name:** STUDYVERSE AI
- **Tagline:** *Your Personal AI Teacher for Every Exam.*
- **Product Type:** AI-powered Indian education and competitive examination preparation SaaS platform.
- **Core Goal:** Provide a unified, production-grade digital learning environment (not a simple chatbot) where students prepare for school, government, entrance, and teaching examinations using AI-powered teaching, verified study material, practice questions, mock examinations, handwritten answer evaluation, and personalised learning analytics.
- **Scale Target:** Designed from day one to scale from initial launch to thousands or millions of students.

---

## 2. Project Rules & Working Agreements

1. Understand the complete product specification before writing code.
2. Never forget, remove, simplify, or silently change approved requirements.
3. No fake functionality, dead buttons, or dummy data where real backend integration is required.
4. Never claim a feature is complete without implementing it, or a test passed without executing it.
5. Preserve existing working code when fixing bugs.
6. Develop step by step; do not advance to the next major step until the current step is implemented and tested.
7. Maintain all 8 living documents after every completed milestone.

---

## 3. Target Users & Role Categories

Each user group receives dedicated permissions (RBAC) and role-appropriate interfaces.

### A. School Students
- Class 10 students
- Class 12 students
- Board examination students

### B. Government Examination Candidates
- Police recruitment candidates
- SSC candidates
- Railway candidates
- Banking candidates
- UPSC and BPSC candidates
- State government examination candidates

### C. Entrance Examination Candidates
- JEE students
- NEET students
- Defence examination candidates

### D. Teaching Examination Candidates
- CTET candidates
- STET candidates
- TET candidates

### E. Parents
- Monitor linked student learning progress, readiness, and consistency.

### F. Teachers & Content Experts
- Subject experts
- Question reviewers
- Educational content managers

### G. Platform Administrators
- Super administrators
- Content administrators
- Support administrators
- Finance administrators
- AI administrators

---

## 4. Dynamic Examination Ecosystem

The examination catalogue must be **100% dynamic and database-driven** (never hardcoded in frontend components or backend business logic). New examinations, updated syllabi, and new exam patterns must be addable via configuration without rewriting code.

> *Note:* This list defines the initial supported examination catalogue structure, not a claim that verified content for every exam already exists at launch.

| # | Category | Initial Exams / Boards | Key Configurable Traits |
|---|---|---|---|
| 1 | **School Education** | Bihar School Examination Board (BSEB), CBSE, ICSE (Classes 9, 10, 11, 12) | Board + class + academic year; configurable subjects (Math, Science, Physics, Chemistry, Biology, English, Hindi, Social Science, History, Geography, Political Science, Economics, Accountancy, Business Studies, Computer Science) |
| 2 | **Police Examinations** | Bihar Police, SSC GD, State Police recruitment, other configurable police exams | Configurable by exam & official notification (GK, General Science, Math, Reasoning, Current Affairs, Hindi, English) |
| 3 | **SSC Examinations** | SSC CGL, SSC CHSL, SSC MTS, SSC CPO, SSC GD | Subjects, sections, syllabus, marking scheme, time limits, negative marking, exam stages |
| 4 | **Railway Examinations** | RRB NTPC, RRB Group D, RRB ALP, other configurable railway exams | Stage-wise patterns and configurable subjects |
| 5 | **Banking Examinations** | IBPS PO, IBPS Clerk, SBI PO, SBI Clerk, RBI exams, other banking exams | Prelims/Mains stages, sectional timing/marks |
| 6 | **Civil Services** | UPSC, BPSC, State PSC exams | Preliminary and Mains preparation where applicable |
| 7 | **Engineering** | JEE Main, JEE Advanced | Exam-specific patterns, negative marking, subject weighting |
| 8 | **Medical** | NEET UG | Exam-specific pattern, marking scheme, syllabus |
| 9 | **Defence** | NDA, CDS, Agniveer, other configurable defence exams | Written exam patterns & configurable eligibility |
| 10 | **Teaching** | CTET, Bihar STET, State TET, other teacher recruitment exams | Paper-wise/stage-wise configurable syllabus |

---

## 5. Examination Configuration Model & Versioning

Every examination stores 25 configurable attributes:
1. Examination name
2. Examination category
3. Conducting authority
4. State or national level
5. Academic year
6. Examination year
7. Official notification reference
8. Eligibility information
9. Age requirements
10. Educational requirements
11. Syllabus
12. Subjects
13. Chapters
14. Topics
15. Examination pattern
16. Number of questions
17. Maximum marks
18. Duration
19. Section-wise marks
20. Negative marking
21. Examination stages
22. Language availability
23. Official source reference
24. Verification status
25. Publication status

### Versioning Rule
- Every official syllabus or pattern change creates a **new immutable version** linked to the parent exam.
- Historical versions remain preserved so past attempts, PYQs, and student records stay accurate and auditable.

---

## 6. Student Personalisation & Multi-Profile System

- A student can maintain **multiple simultaneous examination profiles** (e.g., *Bihar Police + SSC GD*, or *Class 12 BSEB + JEE Main*).
- Profiles remain **strictly isolated**: syllabi, subjects, exam patterns, and readiness scores never mix across profiles.
- Each profile stores:
  - Selected examination (and active version)
  - Target examination date
  - Current preparation level (Beginner / Intermediate / Advanced)
  - Preferred language (Hindi / English / Hinglish)
  - Daily study goal
  - Available study hours
  - Weak subjects
  - Strong subjects
  - Learning progress

---

## 7. Language System

- **Primary Supported Languages:** Hindi, English, Hinglish.
- **No Unnecessary Mixing:** Responses remain strictly in the chosen language/script.
  - Hindi: *"आज हम प्रतिशत का सवाल आसान तरीके से समझेंगे।"*
  - English: *"Today we will understand percentages with simple examples."*
  - Hinglish: *"Aaj hum percentage ko simple examples ke saath samjhenge."*
- **Controls:** Quick language switch option; independent configuration of **question language** and **explanation language** where appropriate.
- **Unicode Integrity:** Full UTF-8 / Unicode support across PostgreSQL, APIs, React/React Native UI, PDFs, and exported notes.

---

## 8. Structured AI Learning Experience

- **Adaptive Levels:** Beginner, Intermediate, Advanced.
- **8-Part Structured Explanation Format** (where suitable):
  1. Concept introduction
  2. Simple definition
  3. Step-by-step explanation
  4. Example
  5. Important points
  6. Common mistakes
  7. Practice questions
  8. Understanding check
- **Active Comprehension Loop:** AI never assumes understanding after one explanation; it offers follow-up practice and diagnoses misconceptions.

---

## 9. Examination Data Quality & Content Categorisation

Three strictly separated content categories (clearly badged in UI, API, and DB):
1. **Verified Previous Year Questions (PYQs):** Linked to an identifiable examination, year, and available paper details.
2. **Teacher-Verified Important Questions:** Selected and reviewed by authorised subject experts.
3. **AI-Generated Practice Questions:** Generated using the applicable syllabus and learning objectives.

**Compliance Rules:**
- Never misrepresent AI-generated questions as actual examination questions.
- Never claim that any question is guaranteed to appear in an exam.

---

## 10. Examination Readiness System

Analyses student data across:
- Syllabus completion
- Mock test performance
- Accuracy
- Time management
- Topic-wise performance
- Revision completion
- Repeated mistakes

Displays a preparation readiness indicator with a mandatory, clear disclaimer stating it is an **educational progress estimate**, not a guarantee of passing or securing a rank.

---

## 11. Future Expansion Readiness (Extensibility)

Architecture must avoid locking out future modules (without over-building them now):
- Additional Indian state exams & school boards
- Additional regional languages
- International examinations
- Teacher subscriptions
- Institutional & coaching centre accounts
- Educational partnerships

---

## 12. Target Final Platform Modules (From Part 1)
- Student web app (React + TypeScript)
- Android app (React Native)
- Admin dashboard
- Django backend & PostgreSQL database
- AI Teacher & RAG system
- Question bank, PYQ system, Important Question Intelligence
- Mock tests & Handwritten answer checking
- Study planner & Performance analytics
- Subscription system & Payment integration
- Security, Automated tests, Complete documentation, Downloadable ZIP archive


---

# PART 3 — USER ACCOUNT, AUTHENTICATION & ACCESS CONTROL

**Added:** 2026-12-22 (Version 0.3)

## 13. Account System & 9 Roles

Every account has a unique internal identifier (UUID recommended) and receives strictly least-privilege backend-enforced permissions.

1. **Student** — Multi-profile exam prep, AI Teacher, mocks, personal analytics, bookmarks, revision.
2. **Parent** — Separate account; read-only progress of approved linked students only.
3. **Teacher** — Assigned subjects, educational material (when authorised), review tasks.
4. **Subject Expert** — Review questions/explanations, submit verification decisions, correction notes.
5. **Content Manager** — Manage examinations, syllabi, versions, content, question publication workflows.
6. **Support Admin** — Support tickets, account help, permitted read-only account info.
7. **Finance Admin** — Transactions, payment support, subscription reports, authorised refunds.
8. **AI Manager** — AI provider configs, model settings, quality reports, usage limits, error monitoring.
9. **Super Admin** — Full platform administration, manage admins/permissions/config, audit logs.

## 14. Registration, Verification & Login Flows

### Registration Methods
- **Phone number registration** (with OTP verification)
- **Email registration** (with email token verification)
- **Google OAuth authentication** (backend ID token verification)

### Registration Fields (Data Minimisation)
Full name, phone number, email address, password (when password-based), preferred language, date of birth (where required), country, state, optional profile photo. No private personal data exposed publicly.

### Phone OTP Verification
- Workflow: Enter number → backend validates → request OTP via configurable SMS provider → student submits OTP → backend verifies → mark phone verified.
- Security: Cryptographically secure OTP, short expiry, limited attempts & resends, rate limits, anti-enumeration, no secrets in frontend, never log OTPs in production, no permanent fixed OTP. Development-only test mode when SMS provider is unconfigured. Never pretend live SMS works before credentials are tested.

### Email Verification
- Expiring, single-use, securely generated token sent via configurable email provider; resend with rate limiting; clear errors; prevent token reuse.

### Google OAuth Login
- Verify Google ID token on backend (issuer, audience, expiry); never trust client-supplied identity; safe new-user creation & existing-account linking; prevent takeover; never store Google passwords.

### Login & Password Management
- Login via Phone+Password (where enabled), Email+Password, or Google.
- Supports secure "Remember me", active session management, logout, logout from all devices, account status checks, rate limiting, suspicious login detection, and non-enumerating error messages.
- Password flows: Set, Change, Forgot, Reset, strength validation, Django secure hashing, never plaintext or emailed passwords, expiring single-use reset tokens, notify user on important password changes.

## 15. 12-Step Student Onboarding & Multiple Exam Profiles

1. Welcome screen
2. Confirm basic profile details
3. Preferred language (Hindi / English / Hinglish)
4. Education level (Class 9, 10, 11, 12, Graduate, Postgraduate, Other)
5. Examination category
6. Examination selection
7. Subjects (when applicable)
8. Target examination date (if known)
9. Daily study goal
10. Current preparation level (Beginner / Intermediate / Advanced)
11. Complete onboarding
12. Open personalised student dashboard

Optional steps are skippable and editable later. Do **not** force school-specific fields on government-exam-only candidates.

**Multiple Exam Profiles:** Changing active exam never deletes other profiles. Each profile maintains separate syllabus progress, subjects, study plans, mock history, performance analysis, bookmarks, and revision records.

## 16. Parent Account & Consent-Based Linking
- Separate registration, login, and dashboard.
- Linking requires: **Student invitation → Student approval → Active connection** (with status tracking and revoke control).
- Restricted access: Parents **cannot** access student password, private AI conversations, private messages, private uploaded documents, or payment credentials.
- Must respect age-related privacy and applicable child protection requirements.

## 17. Account Lifecycle States
- `PENDING_VERIFICATION` — Limited access (verify/complete onboarding/logout only).
- `ACTIVE` — Normal role-permitted access.
- `TEMPORARILY_LOCKED` — Blocked login after abuse/repeated failures until cooldown/admin unlock.
- `SUSPENDED` — Restricted features blocked; appeal/support visibility only.
- `DISABLED` — Admin-disabled; login denied.
- `DELETION_REQUESTED` — Grace/waiting period before anonymisation; user can cancel within period.
- `DELETED_OR_ANONYMISED` — Personal data erased/anonymised; legally required payment & audit records retained.

## 18. Session Management & Account Deletion
- Active session tracking: device label (minimal), approximate info, last active timestamp, logout current / other / all devices.
- Account deletion: request → confirmation → waiting period (if legally required) → deletion/anonymisation with clear explanation of retained legal/payment/audit records.

## 19. Required Account & Auth UI Screens (18)
1. Student registration | 2. Student login | 3. Phone OTP verification | 4. Email verification | 5. Google login | 6. Forgot password | 7. Reset password | 8. Student onboarding | 9. Student profile | 10. Parent registration | 11. Parent dashboard | 12. Teacher dashboard | 13. Subject expert dashboard | 14. Admin login | 15. Admin user management | 16. Session management | 17. Account security settings | 18. Account deletion request.

Every screen requires: loading, validation, error, success, and empty states, plus responsive layout and accessibility support.


---

# PART 4 — STUDENT APPLICATION UI/UX SPECIFICATION

**Added:** 2026-12-22 (Version 0.4)

- Full screen-by-screen details: `STUDENT_UI_SPECIFICATION.md`
- Tokens, typography, themes & components: `DESIGN_SYSTEM.md`
- Routes, tabs & back-navigation: `STUDENT_NAVIGATION_MAP.md`
- Reusable component mapping: `SCREEN_COMPONENT_MAP.md`
- UI/UX test matrix: `UI_TESTING_PLAN.md`

### Key Decisions Locked in Part 4
- Original STUDYVERSE AI visual identity across Android phones, tablets, laptops, desktops, and web browsers.
- Persistent Light & Dark theme support with Devanagari Hindi + English typography.
- Mobile 5-tab bottom navigation (`Home`, `Learn`, `AI Teacher`, `Practice`, `Profile`); Desktop sidebar/top navigation; proper browser and Android back behaviour.
- 11-screen resumable Student Onboarding with back/edit and saved progress.
- 11-section Student Home Dashboard powered strictly by live backend APIs (zero fake stats).
- Every screen implements 6 required states (initial loading, success, empty, error, offline/network failure, retry) plus keyboard/screen-reader/contrast accessibility and confirmation modals for destructive actions.


---

# PART 5 — AI TEACHER SYSTEM

**Added:** 2026-12-22 (Version 0.5)  
Full specification: `AI_TEACHER_SPECIFICATION.md`

- **17 real UI controls** (chat, history, image/PDF/voice inputs, language & mode switch, stop, regenerate, copy, feedback, clear, delete).
- **6 Teaching Modes:** Teach (12-step), Explain, Solve (8-step numerical + logical theory), Practice, Revision, Follow-up.
- **5 Personalisation Levels:** Beginner, Basic, Intermediate, Advanced, Competitive Examination Level (backward-compatible with Part 2's onboarding levels).
- **Multilingual:** Hindi, English, Hinglish (mixed-language input understood; math/science notation preserved).
- **Multimodal:** Secure image OCR (low-confidence confirm/edit), PDF RAG learning (configurable limits), configurable STT/TTS voice I/O.
- **Verified RAG & Quality Control:** Filters strictly to verified/approved exam/version/syllabus chunks; separates general AI knowledge from verified syllabus; zero fabricated citations; Socratic learning option.
- **Provider-Independent Backend:** Swappable AI service layer, backend-only secrets, token/cost tracking, `Free`/`Pro`/`Premium`/admin quotas, safe caching, prompt-injection defense, academic integrity guardrails.
- **12 AI Database Entities** & full API/Admin/Testing plans synced to `DATABASE_SCHEMA.md`, `API_DOCUMENTATION.md`, `SECURITY_STRATEGY.md`, and `TEST_REPORT.md`.


---

# PART 6 — QUESTION BANK & PREVIOUS YEAR QUESTIONS (PYQ) SYSTEM

**Added:** 2026-12-22 (Version 0.6)  
Full specification: `QUESTION_BANK_SPECIFICATION.md`

- **3 strict categories:** Verified PYQs, Teacher-Verified Important Questions, and AI-Generated Practice Questions (clearly badged; never misrepresented or guaranteed).
- **15 question types** with type-specific answer validation (including numerical tolerance/units and awaiting-verification state when keys are unconfirmed).
- **Paginated, indexed search & filters** linked to the dynamic database-driven exam catalogue and immutable syllabus versions.
- **8-state verification workflow** (`Draft` → `AI Checked` → `Pending Expert Review` → `Verified` → `Published` + `Rejected`/`Archived`/`Under Correction`); duplicate detection; student reporting; CSV/XLSX/JSON bulk import with preview & row-level error reports.
- **Copyright & source licensing management**; **18 DB models**, planned APIs, and **24 planned tests** logged across project docs.


---

# PART 7 — AI IMPORTANT QUESTION INTELLIGENCE & TOPIC PRIORITY

**Added:** 2026-12-22 (Version 0.7)  
Full specification: `EXAM_INTELLIGENCE_SPECIFICATION.md`

- **Honest evidence rules:** Zero fabricated stats/PYQs, no missing-as-zero distortions, no *"guaranteed/100% sure/leaked"* claims, mandatory coverage & confidence indicator.
- **3 distinct frequency metrics:** Total mapped questions, papers containing topic, examination years represented.
- **Dual priority scoring:** Separate **Exam-Oriented Priority** (shared) and **Personal Learning Priority** (private), versioned admin-configurable methodology, mandatory reason text for every label.
- **Views & analytics:** Dashboard (15 metrics), chapter/topic analysis, year comparison, official vs inferred exam pattern analysis, accessible charts with data ranges, direct AI Teacher launch.
- **Background incremental updates** with `AnalysisVersion` preservation; **15 new DB models** & **22 planned tests** logged.


---

# PART 8 — MOCK TEST, REAL EXAM SIMULATOR & RESULT ANALYSIS

**Added:** 2026-12-22 (Version 0.8)  
Full specification: `MOCK_TEST_SPECIFICATION.md`

- **8 mock test categories** (Full-length, Subject, Chapter, Topic, Daily, PYQ Simulation, Custom, Weak Topic).
- **Server-authoritative timer** & strict API expiry rejection; **5 CBT question statuses**; **idempotent auto-save** with honest sync statuses.
- **Decimal scoring engine** (`Decimal`, zero float error), configurable section rules, immutable attempt snapshots, atomic manual/auto submit.
- **Exact result formulas**, detailed review, **Ask AI Teacher** integration, opt-in Study Planner suggestions, cohort-guarded rank & percentile.
- **8-state admin workflow**, backend-only scoring, **17 DB models**, API plan, and **35 planned tests**.


---

# PART 9 — AI ANSWER CHECKER & HANDWRITTEN ANSWER EVALUATION (Sections 1–34)

**Added:** 2026-12-22 (Version 0.9)  
Full specification: `ANSWER_CHECKER_SPECIFICATION.md`

- Mandatory disclaimer: estimated marks are **AI-generated estimates for learning purposes**, never official examination marks.
- 4 submission methods (Handwritten images, Typed editor, Multi-page PDF, Q+A together), Hindi/English/mixed OCR with low-confidence confirm/edit, multi-page matching.
- 5 evaluation modes, configurable subject/exam rubrics, step-wise marks, Math/Science/Language checkers, 5 styles of clearly labelled improved answers, human review preserving original AI results.
- 13 processing statuses, modular provider-independent backend, private storage security, prompt-injection defense, `Free`/`Pro`/`Premium` quotas, **18 DB models** (94 total planned), **35 planned tests**.


---

# PART 10 — SMART STUDY PLANNER, TIMETABLE, REVISION & SPACED REPETITION (Sections 1–32)

**Added:** 2026-12-22 (Version 0.10)  
Full specification: `STUDY_PLANNER_SPECIFICATION.md`

- Realistic AI planning constrained deterministically by student availability (sleep, school/college, coaching, work, meals, breaks, rest days); never overwrites manual plans silently.
- Daily/Weekly/Monthly roadmaps, in-app Calendar, 14 task types, active Study Session Tracker (paused time excluded).
- Missed-task recovery, consent-based Adaptive Replanning with version history, Spaced Repetition & Revision Queue, Flashcards (Hindi/English/Hinglish), Mastery indicators.
- Multi-exam combined timetable option, optional non-shaming streaks, private notes, consent-gated parent/teacher views, offline-aware sync design, **21 DB models** (115 total planned).


---

# PART 11 — STUDENT PERFORMANCE ANALYTICS & LEARNING INSIGHTS (Sections 1–32)

**Added:** 2026-12-22 (Version 0.11)  
Full specification: `PERFORMANCE_ANALYTICS_SPECIFICATION.md`

- Measured vs. AI-estimated strictly separated; timezone-aware filters; honest missing-data handling; zero pass/rank guarantees or innate-intelligence labels.
- Overall/Subject/Chapter/Topic/Mock/Trend/Study/Revision/Answer-Writing analytics, 7-category Weakness Detection, Mistake Analysis, Readiness Indicator with 4 Data Confidence labels.
- Goals, compatible-only comparisons, previewable PDF reports, customizable dashboard widgets, multi-exam isolation, aggregated anonymised Admin analytics, consent-gated Parent/Teacher summaries.
- 5-layer hybrid deterministic + AI analytics engine; **16 DB models** (131 total planned).


---

# PART 12 — EXPANDED QUESTION BANK, PYQ MANAGEMENT & SMART PRACTICE (Sections 1–31)

**Added:** 2026-12-22 (Version 0.12 — Extends Part 6)  
Full specification: `QUESTION_BANK_SPECIFICATION.md` (v0.2)

- Expands to **5 content categories** (adds Teacher-Created & Personal Student Qs), **16 question types**, **8 smart practice modes**, XSS-safe rich content (math/tables/audio/sub-questions).
- Adds **Mistake Notebook** (auto-logged wrong answers; retry-driven mastery), private personal collections, **separate multilingual translations**, **anonymous question analytics** (min sample guard), **student AI question generation + validation pipeline**, **PDF OCR bulk import**, and strict copyright/anti-scraping rules.
- Adds 8 extension models to Part 6 (139 total planned before noted schema consolidations).


---

# PART 13 — CURRENT AFFAIRS, DAILY NEWS & GENERAL KNOWLEDGE (Sections 1–30)

**Added:** 2026-12-22 (Version 0.13)  
Full specification: `CURRENT_AFFAIRS_SPECIFICATION.md`

- Fact-checked, source-attributed, copyright-compliant Current Affairs & GK across **25 dynamic categories** plus **Bihar Special**, **Government Schemes** (proposed vs. approved vs. implemented), and **Reports/Rankings/Indexes**.
- Primary sources first (PIB, ministries, Bihar Govt, RBI, SEBI, ECI, ISRO, DRDO, Supreme Court, UN, World Bank, IMF); controlled 12-step ingestion; zero unauthorized scraping.
- Daily/Weekly/Monthly compilations + previewable Hindi/English PDFs; 9-part AI summaries (clearly labelled); 12 quiz modes; Flashcards/Spaced Repetition; verified event timelines; editorial fact-check workflow with correction notices & freshness tracking; **27 DB models** (166 total planned before consolidations).


---

# PART 14 — DIGITAL NOTES, SMART NOTEBOOK, FORMULA BOOK & PERSONAL LIBRARY

**Added:** 2026-12-22 (Version 0.14)  
Full specification: `NOTES_AND_PERSONAL_LIBRARY_SPECIFICATION.md`

- Private-by-default rich-text notes (XSS-safe), drawing canvas, folders/subfolders, multi-topic linking, syllabus-drift warnings.
- Dedicated **Formula Book**, **Definitions Book**, **Vocabulary Book (EN/HI/Hinglish)**, **Quick Revision Facts**, and **Interactive Editable Mind Maps**.
- Private document uploads (magic-byte validation), OCR with confirm/edit, in-app PDF reader & annotations, AI-assisted notes/summaries (preview before save, never silent overwrite).
- Auto-save, `NoteVersion` history, selective offline-aware sync, recycle bin, PDF/TXT/DOCX/JSON exports, permissioned sharing (`Private`/`View`/`Comment`/`Edit`), **23 DB models** (189 total planned), **42 planned tests**.


---

# PART 15 — VIDEO LEARNING, RECORDED COURSES & LIVE CLASSES (Sections 1–31)

**Added:** 2026-12-22 (Version 0.15)  
Full specification: `VIDEO_LEARNING_SPECIFICATION.md`

- Dynamic hierarchy (`Exam → Subject → Chapter → Topic → Course → Section → Lecture`), admin-verified instructors, zero fake videos/live statuses/ratings.
- Responsive `0.5x–2x` player, configurable HLS/DASH adaptive streaming + expiring signed URLs, progress sync, private timestamp notes, labelled transcripts/subtitles, verified chapters.
- Live classroom (timezone-aware, moderated, polls/Q&A, connected-duration attendance, consent-based recording), backend-verified enrollments, video quizzes, transcript-grounded AI assistant, licensed-only offline, background transcoding pipeline, copyright takedown, **28 DB models** (217 total planned).


---

# PART 16 — DOUBT SOLVING, COMMUNITY, DISCUSSION FORUM & PEER LEARNING

**Added:** 2026-12-22 (Version 0.16)  
Full specification: `COMMUNITY_AND_DOUBT_SOLVING_SPECIFICATION.md`

- Text/image/handwritten/PDF doubt solving combining labelled **AI Teacher** explanations and real **Teacher queue** across **11 statuses**.
- Exam- & subject-wise communities, XSS-safe forum, nested replies, accepted vs. teacher-reviewed vs. AI vs. student badges, study groups, optional child-safe DM (blocks unrestricted minor↔adult messaging).
- 13 report categories, AI + human moderation, blocking, appeals, reporter protection, strict anti-IDOR security, **28 DB models** (245 total planned), **42 planned tests**.


---

# PART 17 — PARENT DASHBOARD, TEACHER PORTAL & ASSIGNMENT MANAGEMENT

**Added:** 2026-12-22 (Version 0.17)  
Full specs: `PARENT_DASHBOARD_SPECIFICATION.md` · `TEACHER_PORTAL_SPECIFICATION.md` · `ASSIGNMENT_MANAGEMENT_SPECIFICATION.md`

- **Parent Dashboard:** Student-approved revocable linking, configurable `ParentPermission` (zero access to private AI chats/notes/DMs/docs/passwords/OTPs/payments), multi-student isolation, PDF platform reports, authorised parent-teacher communication.
- **Teacher Portal:** Assigned classes/students only (anti-IDOR), evidence-based verification, separate assignment & doubt queues, copyright-checked materials, announcements, live classes (Part 15), aggregated analytics.
- **Assignment Management:** 12 assignment types, 9 statuses, UTC→local timezone safety, duplicate-safe submission, grading history, **AI-assisted checking that never silently finalizes grades**.
- ~21 net-new DB models (reusing Part 3/15 core identities → **266 total planned**) & **42 planned tests** (**440+ total, 0 executed**).


---

## Part 18 — Admin Control Center, Platform Operations, Content Management & System Configuration (v0.18)
Full specs: `ADMIN_CONTROL_CENTER_SPECIFICATION.md` · `ADMIN_ROLE_PERMISSION_MATRIX.md` · `ADMIN_SECURITY_SPECIFICATION.md` · `CONTENT_MANAGEMENT_WORKFLOW.md` · `AI_MANAGEMENT_SPECIFICATION.md` · `PAYMENT_MANAGEMENT_SPECIFICATION.md` · `SUPPORT_SYSTEM_SPECIFICATION.md` · `SYSTEM_OPERATIONS_SPECIFICATION.md` · `DATA_PRIVACY_AND_RETENTION.md`

- **12 Least-Privilege Admin Roles** enforced server-side with separate admin auth, mandatory MFA, session visibility, lockout, step-up verification, and immutable `AdminAuditLog`.
- **Central Governance:** Real DB-backed dashboard stats, user/verification lifecycle (7 states; student consent/privacy boundaries preserved), versioned exam/syllabus, Question Bank/PYQ provenance, central `Draft`→`AI Checked`→`Pending Review`→`Verified`→`Published` workflow, Current Affairs corrections, Video/Live management, Teacher/Parent/Assignment oversight.
- **AI, Finance & Ops:** Provider/model/prompt versioning & safety locks, usage/cost monitoring, backend-verified subscriptions/payments/refunds, notifications w/ quiet hours, moderation & appeals, support tickets (hidden internal notes, no unapproved SLA), platform settings & feature flags, integration health, Celery/Redis/DB/API monitoring, encrypted verified Backup/Restore/DR (RPO/RTO), DPDP privacy/retention/deletion/anonymization, bulk CSV/XLSX validated preview imports.
- **Database & Tests:** ~20 net-new DB entities added (#259–#278; ~10 overlapping Part 18 proposals flagged for consolidation with Parts 5/10/12/13/16) → **278 canonical-numbered planned entities**; **44 planned tests** → **484+ total (0 executed)**.


---

## Part 19 — Global Search Engine, Smart Discovery & Personalized Recommendations (v0.19)
Full specs: `GLOBAL_SEARCH_SPECIFICATION.md` · `SEARCH_ARCHITECTURE.md` · `SEARCH_API_DOCUMENTATION.md` · `SEARCH_DATABASE_DESIGN.md` · `SEARCH_RANKING_STRATEGY.md` · `SEARCH_PRIVACY_AND_SECURITY.md` · `SEARCH_TESTING_PLAN.md` · `SEARCH_ADMIN_GUIDE.md`

- **Hybrid Retrieval:** Cost-efficient PostgreSQL FTS + `pgvector` semantic search + Redis permission-segmented cache + Celery async indexing (adapter ready for future engine migration).
- **Multilingual & Multimodal:** Hindi (Devanagari), English, Hinglish, mixed queries, Unicode normalization; debounced autocomplete, category-specific filters, intent detection, voice search (opt-in STT), and image search (OCR w/ low-conf confirm).
- **Privacy & ACL:** Backend enforces visibility, RBAC, subscription tier, private notes/chats/DMs exclusion **before** returning results or suggestions; private `RecentSearch`, `SavedSearch`, and `SearchAlert` controls; aggregated zero-result analytics only.
- **Database & Tests:** 10 net-new search entities (#279–#288 → **288 canonical-numbered planned entities** before ~20 noted consolidations); **33 planned tests** (**517+ total, 0 executed**).


---

## Part 20 — Centralized Notification, Communication, Reminder & Alert Management (v0.20)
Full specs: `NOTIFICATION_SYSTEM_SPECIFICATION.md` · `NOTIFICATION_API_DOCUMENTATION.md` · `NOTIFICATION_DATABASE_DESIGN.md` · `NOTIFICATION_PROVIDER_SETUP.md` · `NOTIFICATION_SECURITY_GUIDE.md` · `NOTIFICATION_TESTING_PLAN.md`

- **Single Centralized Service** used by all 21 modules (In-App Center, Android FCM Push, Web/Desktop Push w/ explain-before-prompt, Email, DLT-compliant Indian SMS, Reminders, Critical Alerts).
- **21 Categories**, Hindi/English/Hinglish safe templates, user preferences (essential security alerts locked from accidental disable), quiet hours & UTC→local timezone/DST handling, Celery + Redis scheduler, 4 priorities (`Critical`/`High`/`Normal`/`Low`), exponential backoff/DLQ/idempotency, deep-link re-authorization, zero secrets/OTPs in push payloads.
- **Database & Tests:** 11 canonical notification entities (#289–#299, consolidating earlier per-module notification tables) → **299 canonical-numbered planned entities**; **25 planned tests** (**542+ total, 0 executed**).


---

## Part 21 — Subscription, Membership, Payment, Billing & Revenue Management (v0.21)
Full specs: `SUBSCRIPTION_SYSTEM_SPECIFICATION.md` · `PAYMENT_GATEWAY_ARCHITECTURE.md` · `PAYMENT_API_DOCUMENTATION.md` · `PAYMENT_DATABASE_DESIGN.md` · `BILLING_AND_INVOICE_GUIDE.md` · `PAYMENT_SECURITY_GUIDE.md` · `SUBSCRIPTION_TESTING_PLAN.md`

- **Configurable Tiers & Durations:** `Free`, `Pro`, `Premium`; Monthly/Quarterly/Half-yearly/Yearly/Custom; tax-transparent final payable amount; zero misleading "unlimited" claims.
- **India-First Payment Adapter:** Razorpay primary candidate (swappable adapter); 12-step backend-only verification (signature + exact amount + currency + order ID); HMAC-verified idempotent webhooks; never activates on frontend success alone; zero raw cards/CVV/UPI PIN/banking passwords stored.
- **Lifecycle, Quotas & Billing:** 9 subscription statuses, upgrade/downgrade proration, opt-in auto-renewal, backend-validated coupons & referrals, strict wallet/credit separation (`WalletLedger` conditional on RBI/legal review), backend `UsageQuota`, sequential auditable invoices, audited refunds, safe failed/pending reconciliation, collected vs. pending revenue analytics.
- **Database & Tests:** 17 planned billing entities (#300–#316 → **316 canonical-numbered planned entities** before final consolidation pass); **24 planned tests** (**566+ total, 0 executed**).


---

## Part 22 — Cybersecurity, Data Protection, Privacy & Anti-Fraud System (v0.22)
Full specs: `SECURITY_ARCHITECTURE.md` · `CYBERSECURITY_POLICY.md` · `DATA_PROTECTION_POLICY.md` · `PRIVACY_AND_CONSENT_SPECIFICATION.md` · `AI_SECURITY_GUIDE.md` · `API_SECURITY_GUIDE.md` · `INCIDENT_RESPONSE_PLAN.md` · `BACKUP_AND_DISASTER_RECOVERY.md` · `SECURITY_TESTING_PLAN.md` · `THIRD_PARTY_SECURITY_REVIEW.md`

- **11-Layer Defence-in-Depth:** Frontend, Mobile (React Native), API, PostgreSQL (non-public, TLS, least privilege), private signed storage (magic-byte + malware scan), AI prompt-injection/RAG isolation, Celery/Redis, Payments, Admin, Notifications, Infrastructure.
- **Auth, Privacy & Child Safety:** Argon2id, OTP limits, MFA (OTP/TOTP/Passkeys), anti-enumeration, granular unbundled consent, owner-only AI chats, DPDP-aligned child-data & minor↔adult messaging protections, anti-fraud with human review & appeal (no auto-punishment on uncertain score), 8-stage Incident Response, encrypted verified backups, OWASP ASVS/MASVS testing plan.
- **Database & Tests:** 5 genuinely net-new security entities (#317–#321; 8 overlapping items consolidated with Parts 3/18) → **321 canonical-numbered planned entities**; **24 planned security tests** (**590+ total, 0 executed**).


---

## Part 23 — Offline Learning, Data Synchronization, Download Manager & Local Backup (v0.23)
Full specs: `OFFLINE_LEARNING_SPECIFICATION.md` · `OFFLINE_STORAGE_ARCHITECTURE.md` · `DATA_SYNC_ARCHITECTURE.md` · `SYNC_CONFLICT_RESOLUTION.md` · `DOWNLOAD_MANAGER_SPECIFICATION.md` · `OFFLINE_SECURITY_GUIDE.md` · `OFFLINE_TESTING_PLAN.md`

- **3-Tier Classification:** Fully Offline (downloaded notes/flashcards/revision/Q sets/local history), Limited Offline (local practice/drafts/session tracking/note edits/saved plan), Online Required (live AI Teacher, real-time Answer Checker, payments, live classes, real-time community, server-authoritative mock exams & official ranks, server auth).
- **Local Storage & Sync:** Android/RN SQLite + private sandbox; Web IndexedDB; chunked/resumable Download Manager (Wi-Fi/charging/data controls, licensed & DRM-compliant only); idempotent incremental sync (WorkManager / browser bg sync / foreground / Celery); safe conflict preservation (never silently overwrites important user work); local-only search; logout/deletion/expiry cleanup.
- **Database & Tests:** 11 planned offline entities (#322–#332 → **332 canonical-numbered planned entities** before final consolidation pass); **23 planned tests** (**613+ total, 0 executed**).


---

## Part 24 — Help Center, Customer Support, AI Support Assistant & Ticket Management (v0.24)
Full specs: `HELP_CENTER_SPECIFICATION.md` · `CUSTOMER_SUPPORT_ARCHITECTURE.md` · `AI_SUPPORT_ASSISTANT_GUIDE.md` · `SUPPORT_TICKET_WORKFLOW.md` · `SUPPORT_API_DOCUMENTATION.md` · `SUPPORT_DATABASE_DESIGN.md` · `SUPPORT_AGENT_GUIDE.md` · `SUPPORT_SECURITY_POLICY.md` · `SUPPORT_TESTING_PLAN.md`

- **Self-Service & AI Triage:** 19 help categories + Part 19 Global Search (HI/EN/Hinglish); RAG-based AI Support Assistant (never requests passwords/UPI PIN/CVV/unnecessary OTPs, never promises refunds or fakes resolution, always escalates unresolved/sensitive cases).
- **Ticketing & SLA:** 4 priorities, 10 statuses, 8 support teams, hidden `is_internal` staff notes, safe previewable bug diagnostics, payment/refund read-only status checks (Part 21), feature requests (no unapproved release dates), honest business-hour SLA targets, redacted Part 20 notifications.
- **Database & Tests:** Reuses Part 18 `SupportTicket`/`SupportTicketMessage`; adds 14 net-new entities (#333–#346 → **346 canonical-numbered planned entities** before final consolidation pass); **20 planned tests** (**633+ total, 0 executed**).


---

## Part 25 — AI Content Moderation, Community Safety, Abuse Prevention & Trust and Safety (v0.25)
Full specs: `TRUST_AND_SAFETY_SPECIFICATION.md` · `CONTENT_MODERATION_ARCHITECTURE.md` · `AI_MODERATION_POLICY.md` · `COMMUNITY_SAFETY_POLICY.md` · `CHILD_SAFETY_SPECIFICATION.md` · `MODERATOR_OPERATIONS_GUIDE.md` · `REPORT_AND_APPEAL_WORKFLOW.md` · `MODERATION_DATABASE_DESIGN.md` · `MODERATION_API_DOCUMENTATION.md` · `MODERATION_TESTING_PLAN.md`

- **18 Safety Categories & Multimodal Pipeline:** Rules + ML + contextual AI + URL reputation + human review across HI/EN/Hinglish text, images, videos (frames/OCR/transcript/metadata — never single thumbnail alone), and audio (uncertainty flagged).
- **Fairness, Child Safety & Appeals:** Never auto-punishes solely on uncertain AI predictions; preserves legitimate academic discussions & separates accuracy from abuse; specialist CSAM/CSE isolation & lawful escalation; restricted DMs; proportionate enforcement + independent human appeals; copyright counter-notice workflow; encrypted evidence ACL.
- **Database & Tests:** Reuses Part 16/18 `ModerationReport`/`Action`/`Appeal` & Part 22 `SecurityIncident`; adds 11 net-new entities (#347–#357 → **357 canonical-numbered planned entities** before final consolidation pass); **22 planned tests** (**655+ total, 0 executed**).


---

## Part 26 — Referral, Affiliate, Student Rewards, Gamification, Achievements & Leaderboards (v0.26)
Full specs: `GAMIFICATION_SYSTEM_SPECIFICATION.md` · `LEARNING_POINTS_AND_LEVELS.md` · `ACHIEVEMENT_AND_BADGE_CATALOGUE.md` · `STREAK_AND_CHALLENGE_RULES.md` · `REFERRAL_PROGRAM_SPECIFICATION.md` · `AFFILIATE_PROGRAM_SPECIFICATION.md` · `REWARD_WALLET_AND_LEDGER.md` · `PAYOUT_MANAGEMENT_SPECIFICATION.md` · `LEADERBOARD_AND_FAIRNESS_POLICY.md` · `REWARD_SECURITY_AND_FRAUD_POLICY.md`

- **Genuine Learning First:** Server-validated learning points (daily/weekly caps, cooldowns, dedupe; login/open alone ≠ study), configurable levels (no pay-to-level), verified badges, compassionate timezone-safe streaks, challenges, and analytics-driven missions.
- **Referrals, Affiliates & 5 Separated Balances:** Unique codes/links/QR (immutable attribution, verified backend conversion only), separate Affiliate role (fixed/%/recurring commissions w/ hold & refund clawback), 5 distinct balances (Learning Points, Promo Credits, Referral Rewards, Affiliate Commission, Refund Balance) + immutable `RewardLedger` + KYC/tax-aware payouts.
- **Fair Leaderboards & Anti-Fraud:** Weekly/monthly/exam/subject/challenge/community boards (no incompatible exam mixing, opt-out identity), branded share cards (zero PII), risk-scored fraud review (never auto-bans shared legitimate devices/networks).
- **Database & Tests:** 25 net-new entities (#358–#382, reusing Part 21 `Referral` & `ReferralReward`) → **382 canonical-numbered planned entities** before final consolidation pass; **21 planned tests** (**676+ total, 0 executed**).


---

## Part 27 — Multi-Language Localization, Translation, Accessibility & Inclusive Learning (v0.27)
Full specs: `MULTILINGUAL_SYSTEM_SPECIFICATION.md` · `LANGUAGE_SUPPORT_MATRIX.md` · `TRANSLATION_ARCHITECTURE.md` · `EDUCATIONAL_TRANSLATION_QUALITY_POLICY.md` · `TRANSLATION_ADMIN_GUIDE.md` · `HINGLISH_AND_TRANSLITERATION_SPECIFICATION.md` · `ACCESSIBILITY_SPECIFICATION.md` · `ACCESSIBILITY_TESTING_PLAN.md` · `INDIAN_LANGUAGE_FONT_AND_RENDERING_GUIDE.md` · `LOCALIZATION_API_DOCUMENTATION.md`

- **P0 Languages:** Hindi, English, Hinglish; architecture ready for Urdu (RTL), Bengali, Bhojpuri, Maithili, Marathi, Gujarati, Punjabi, Tamil, Telugu, Kannada, Malayalam, Odia, Assamese, Sanskrit. Never claims a language is supported until translations & device tests pass.
- **Educational Accuracy & Privacy:** Preserves math/science/chemical formulas, code, units, legal/govt terms, and single canonical `Question` identity; `Draft`→`Machine Translated`→`Human Review`→`Approved`→`Published`; official exam language ≠ study translation; private chats/docs never sent to external translators without legal basis & consent.
- **WCAG Accessibility & Inclusion:** Screen readers, keyboard nav, visible focus, contrast, reduced motion, non-color cues, scalable text, Indian script fonts (`Noto Sans Devanagari` + script families), reading preferences, audio/diagram alternatives (strictly separate from scoring).
- **Database & Tests:** 13 planned entities (#383–#395 → **395 canonical-numbered planned entities** before final consolidation pass); **19 planned tests** (**695+ total, 0 executed**).


---

## Part 28 — AI Personalization, Smart Recommendations, Student Journey & Adaptive Learning (v0.28)
Full specs: `AI_PERSONALIZATION_SPECIFICATION.md` · `STUDENT_JOURNEY_ARCHITECTURE.md` · `ADAPTIVE_LEARNING_ENGINE.md` · `RECOMMENDATION_ENGINE_SPECIFICATION.md` · `PERSONALIZED_STUDY_PATH.md` · `STUDENT_LEARNING_PROFILE.md` · `RECOMMENDATION_EXPLANATION_POLICY.md` · `PERSONALIZATION_PRIVACY_POLICY.md` · `PERSONALIZATION_API_DOCUMENTATION.md` · `PERSONALIZATION_TESTING_PLAN.md`

- **Evidence-Based & Transparent:** Dynamic `StudentLearningProfile` (editable, zero sensitive inference), 8 journey stages (never auto-declares exam-ready), adaptive engine (never shifts difficulty on 1 isolated answer), dynamic strength/weakness classifications w/ evidence, transparent **rule-based first** recommendation engine w/ mandatory reasons & 9 feedback states.
- **Cross-Module Integration:** Dashboard, AI Teacher, Question Bank, Mock Tests, Answer Checker, Study Planner (rest/buffer + approval for major shifts), Revision, Videos, Current Affairs, Notes/Flashcards, Language/Accessibility (never overridden), Goals, Notifications (quiet hours).
- **Privacy & Cost:** Student consent/disable/export/delete controls, zero sharing w/ students or advertisers, cached/event-driven refreshes (zero expensive AI calls per dashboard open).
- **Database & Tests:** 15 net-new entities (#396–#410, reusing Part 11 analytics snapshots) → **410 canonical-numbered planned entities** before final consolidation pass; **21 planned tests** (**716+ total, 0 executed**).


---

## Part 29 — Master System Integration, End-to-End Workflows, Cross-Module Compatibility & Architecture Validation (v0.29)
Full specs: `MASTER_SYSTEM_ARCHITECTURE.md` · `MASTER_MODULE_INVENTORY.md` · `MODULE_DEPENDENCY_MAP.md` · `MASTER_DATABASE_ARCHITECTURE.md` · `MASTER_API_ARCHITECTURE.md` · `MASTER_DATA_FLOW.md` · `COMPLETE_STUDENT_USER_JOURNEY.md` · `CROSS_MODULE_INTEGRATION_SPECIFICATION.md` · `MASTER_ERROR_HANDLING_POLICY.md` · `MASTER_BACKGROUND_JOB_ARCHITECTURE.md` · `MASTER_TESTING_STRATEGY.md` · `SYSTEM_MONITORING_ARCHITECTURE.md` · `DEPLOYMENT_ARCHITECTURE.md` · `INTEGRATION_GAP_ANALYSIS.md`

- **Unified Modular Monolith:** Consolidates all Parts 1–28 specs into **26 Django apps** (+ `core` & `ai_core`) organized across **6 strictly acyclic dependency layers (L0–L5)** communicating via `services.py` contracts and asynchronous domain events / Celery queues (`critical`, `default`, `heavy`, `moderation`).
- **Schema Consolidation Registry:** Preserves **410 canonical-numbered draft DB entities** with **16 mandatory consolidation groups** (~24 duplicate/overlapping proposals merged into canonical models) prior to generating initial Django migrations.
- **Prioritized Gap Analysis & Conflicts Flagged:** Critical (DB schema consolidation + Role taxonomy reconciliation: Part 3 9 roles/5 admin sub-roles vs. Part 18 12 admin roles + Part 26 `Affiliate`), High (live provider credentials, regulatory/legal/tax sign-off, numeric RPO/RTO & backup SLAs), Medium (`ai_core` prompt/cost/context isolation contract, offline SQLite/IndexedDB encryption & DRM vendor, dual-approval ₹ thresholds), Low (canonical filename aliases).
- **Status:** Zero requirements removed; zero application code written; **716+ planned tests (0 executed)**. Awaiting **Part 30** before final architecture approval and implementation.


---

## Part 30 — Final Master Project Specification, Development Roadmap, Implementation Blueprint & Production Readiness (v1.0-spec)
Full specs: `FINAL_MASTER_SPECIFICATION.md` · `DATABASE_MASTER_REFERENCE.md` · `DATABASE_RELATIONSHIP_DIAGRAM.md` · `DATABASE_MIGRATION_PLAN.md` · `IMPLEMENTATION_PHASE_PLAN.md` · `FINAL_GAP_ANALYSIS.md` · `RELEASE_READINESS_CHECKLIST.md` · `SETUP_GUIDE_WINDOWS.md`

- **Specification Complete (Parts 1–30):** **145 specification documents**, **26 unified Django apps** (+ `core` & `ai_core`) across **L0–L5 acyclic layers**, **410 canonical-numbered draft DB entities** (**16 consolidation groups**), **716+ planned tests (0 executed)**.
- **Implementation Roadmap:** **20 controlled phases** with explicit dependency map, Windows/VS Code setup guide, versioned ZIP delivery rules, and universal phase acceptance gates.
- **Unresolved Decisions Logged (`FINAL_GAP_ANALYSIS.md`):** 11 prioritized items (`GAP-001`–`GAP-011`) requiring user sign-off before corresponding phases.
- **Status:** Zero application code written; zero live integrations connected; zero tests executed. **Awaiting explicit user approval to begin Phase 1.**
