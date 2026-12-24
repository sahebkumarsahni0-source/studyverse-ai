# STUDYVERSE AI — Final Master Project Specification (Parts 1–30)

**Version:** 1.0-spec (Part 30 Final Specification Blueprint) · **Last Updated:** 2026-12-22  
**Status:** Specification Complete · **Code Written:** None · **Tests Executed:** 0 · **Integrations Connected:** None  
**Approval State:** Awaiting explicit user approval before starting Phase 1 implementation.

---

## 1. Final Product Identity
- **Product Name:** **STUDYVERSE AI**
- **Tagline:** *Your Personal AI Teacher for Every Exam.*
- **Product Nature:** A comprehensive, production-grade, AI-powered Indian education and competitive examination preparation ecosystem supporting **school students, competitive exam aspirants, teachers, and parents**. Not merely a chatbot, quiz app, or video-course website.
- **Core Tenets:** Dynamic DB-driven Indian exam ecosystem (10 initial categories), 3-language P0 support (Hindi, English, Hinglish + architecture ready for 13+ Indic languages including Urdu RTL), strict separation of verified PYQs vs. teacher-verified vs. AI-generated questions, honest AI-estimate disclaimers, backend-only payment verification, privacy/child-safety by design, and zero fake data or simulated completion claims.

---

## 2. Consolidated Requirement ID Registry & Feature Inventory
All features below are traced across Parts 1–29. Valid statuses: `Approved` | `Needs clarification` | `Planned` | `In development` | `Implemented` | `Tested` | `Released`. Zero features are marked `Implemented`, `Tested`, or `Released`.

| Req ID Range | Domain | Representative Features & Modules | User Roles | Priority | Status |
|---|---|---|---|---|---|
| `CORE-001`–`CORE-010` | Core Platform | Modular monolith, settings, `StoredFile`, audit trail, health checks, feature flags (`core`) | All | P0 | Planned |
| `AUTH-001`–`AUTH-020` | Auth & RBAC | OTP/Email/Google OAuth, Argon2id, sessions, MFA/Passkeys, 7 account states, canonical RBAC (`accounts`, `security`) | All | P0 | Needs clarification (role taxonomy reconciliation) |
| `EXAM-001`–`EXAM-015` | Exam Ecosystem | 10 dynamic categories, 25-field versioned exam config, immutable syllabus tree (`exams`) | All / Admin | P0 | Planned |
| `STUDENT-001`–`STUDENT-015` | Student Learning | Multi-exam isolated profiles, dashboard, onboarding, reading/theme prefs (`dashboard`, `accounts`) | Student | P0 | Planned |
| `AITEACHER-001`–`AITEACHER-020` | AI Intelligence | 17 controls, 6 modes, 8-part explanations, syllabus RAG, OCR/PDF/STT/TTS (`ai_teacher`, `ai_core`) | Student | P1 | Needs clarification (live AI provider selection) |
| `QUESTION-001`–`QUESTION-025` | Question & PYQ | Verified PYQ / Teacher-verified / AI-generated separation, citations, bookmarking, practice (`question_bank`) | Student / Expert | P0 | Planned |
| `INTEL-001`–`INTEL-010` | Exam Intelligence | Dual priority scoring, 3 frequency metrics, topic weightage (`exam_intelligence`) | Student / Expert | P1 | Planned |
| `MOCK-001`–`MOCK-020` | Mock Tests & CBT | Server-authoritative timer, exact `Decimal` scoring, negative marking, post-test analysis (`mock_tests`) | Student | P0 | Planned |
| `ANSWER-001`–`ANSWER-015` | Answer Checker | Handwritten OCR upload, step-wise rubrics, AI-estimate disclaimer (`answer_checker`) | Student / Teacher | P1 | Needs clarification (OCR provider selection) |
| `PLANNER-001`–`PLANNER-015` | Study Management | Smart study planner, SR revision, rest/buffer days, analytics snapshots (`study_planner`, `analytics`) | Student | P1 | Planned |
| `CONTENT-001`–`CONTENT-020` | Content & Knowledge | Current Affairs (PIB/Bihar/govt sources), Digital Notes, Formula Book, Library (`current_affairs`, `notes`) | Student / Editor | P1 | Planned |
| `VIDEO-001`–`VIDEO-015` | Video & Live | HLS/DASH streaming, licensed-only offline, consent-based live recording (`video_learning`) | Student / Teacher | P2 | Needs clarification (video/DRM vendor) |
| `COMM-001`–`COMM-015` | Community & Doubts | Doubt solving, peer threads, zero fake users/activity, minor-safe DMs (`community`) | Student / Teacher | P2 | Planned |
| `PORTAL-001`–`PORTAL-020` | Parent & Teacher | Consent-linked Parent Dashboard, Teacher Portal, 12 assignment types, 9 statuses (`portals`) | Parent / Teacher | P1 | Planned |
| `ADMIN-001`–`ADMIN-025` | Administration | Separate MFA admin auth, RBAC matrix, `Draft`→`Published` content workflow, system ops (`admin_center`) | Admin roles | P0 | Needs clarification (dual-approval ₹ thresholds) |
| `PAYMENT-001`–`PAYMENT-025` | Subscriptions & Billing | Free/Pro/Premium, Razorpay adapter, 12-step backend verification, HMAC webhooks, GST invoices, refunds (`billing`) | Student / Finance | P1 | Needs clarification (legal/GST/AutoPay review) |
| `SECURITY-001`–`SECURITY-025` | Security & Privacy | 11-layer defence-in-depth, DPDP/child consent, prompt-injection defense, IR, backups (`security`) | All / Security | P0 | Needs clarification (RPO/RTO numeric SLAs) |
| `OFFLINE-001`–`OFFLINE-020` | Offline & Sync | 3-tier classification, SQLite/IndexedDB, resumable downloads, conflict preservation (`offline`) | Student | P2 | Needs clarification (SQLCipher/DRM choice) |
| `SUPPORT-001`–`SUPPORT-015` | Help Center & Support | 19 categories, RAG AI triage, 10 statuses, 8 teams, hidden staff notes, SLA (`support`) | All / Support | P1 | Planned |
| `MOD-001`–`MOD-015` | Trust & Safety | 18 categories, multimodal rules+ML+AI+human review, CSAM isolation, appeals (`moderation`) | All / Moderator | P0 | Needs clarification (CSAM legal escalation counsel) |
| `REWARD-001`–`REWARD-020` | Rewards & Gamification | Server-validated points, streaks, referrals, Affiliate, 5 separated balances, KYC payouts (`rewards`) | Student / Affiliate | P2 | Needs clarification (TDS/KYC legal review) |
| `PERS-001`–`PERS-015` | Personalization | Editable `StudentLearningProfile`, 8 journey stages, rule-first explainable recs (`personalization`) | Student | P1 | Planned |
| `LOC-001`–`LOC-015` | Localization & A11y | HI/EN/Hinglish P0, Urdu RTL + 12+ Indic ready, WCAG AA, Noto Sans fonts (`localization`) | All | P0 | Planned |
| `SEARCH-001`–`SEARCH-010` | Global Search | PostgreSQL FTS + `pgvector` hybrid search, Redis segmented cache (`search`) | All | P1 | Planned |
| `NOTIF-001`–`NOTIF-015` | Notifications | Centralized 21-category service: In-App, FCM, Web Push, Email, DLT SMS (`notifications`) | All | P1 | Needs clarification (SMS/DLT/Email providers) |
| `OPS-001`–`OPS-015` | Integration & Deployment | Docker + Linux, CI/CD, monitoring, Celery queues, backup drills (`ops`) | DevOps / Admin | P0 | Planned |

*Detailed per-screen, per-API, and per-test traceability lives in the domain specification files indexed in Section 9.*

---

## 3. Final Technology Stack (Modular Monolith)
| Layer | Technology | Purpose | Essential for v1? | Free/Local Dev Alternative | External Credentials / Paid Notes |
|---|---|---|---|---|---|
| Backend | Python + Django + DRF | Core API, RBAC, ORM, admin workflows | Yes | Built-in local venv | None |
| Web Frontend | React + TypeScript | Student, Parent, Teacher, Admin SPA | Yes | Local Vite dev server | None |
| Android | React Native + TypeScript | Android app (Phase 18) | Phase 18 | Android Emulator / Expo dev | Play Store fee at publish |
| Database | PostgreSQL (+ `pgvector`) | Primary relational DB, UTF-8, FTS, vectors | Yes | Local PostgreSQL / Docker | Managed DB cost at scale |
| Cache / Queue | Redis + Celery | Caching, rate limits, 4 isolated async queues | Yes | Local Redis / Docker | Managed Redis at scale |
| Storage | Private S3-compatible | Uploads, PDFs, handwritten sheets, media | Yes | Local filesystem / MinIO | Cloud storage + egress |
| AI / OCR / Speech | Provider-independent `ai_core` | LLM, RAG embeddings, OCR, STT/TTS | Adapter in v1 | Mock/stub local mode | API keys & token costs |
| Push / Email / SMS | FCM + Email + DLT SMS | Notifications & OTP | Adapter in v1 | Console email / dev OTP log | Firebase, SMTP/SES, Indian DLT SMS |
| Payments | Razorpay India adapter | Subscriptions, webhooks, refunds | Phase 14 | Razorpay Test Mode | Live KYC + transaction fees |
| Video | HLS/DASH adapter | Streaming & licensed offline | Phase 11 | Local MP4 test stream | CDN / DRM costs |
| Containers | Docker + Docker Compose | Reproducible dev & Linux prod deploy | Yes | Docker Desktop / local services | Hosting cost at launch |

---

## 4. Final System Architecture
```mermaid
flowchart TB
    Web["React + TypeScript Web App"] --> API["Django + DRF Modular Monolith API"]
    Android["React Native Android App"] --> API
    API --> Auth["Auth, RBAC & Security Layer (L0)"]
    Auth --> Domains["Domain Apps (L1–L5) via services.py"]
    Domains --> PG["PostgreSQL + pgvector (UTF-8)"]
    Domains --> Redis["Redis Cache & Rate Limits"]
    Domains --> Celery["Celery Workers (critical / default / heavy / moderation)"]
    Domains --> AICore["ai_core Provider Adapter"]
    Domains --> S3["Private S3-Compatible Storage"]
    Celery --> Notif["FCM / Web Push / Email / DLT SMS"]
    Celery --> Billing["Razorpay India (HMAC Webhooks)"]
    AICore --> ExtAI["Configured LLM / OCR / STT / TTS"]
    API --> Mon["Structured Logging, Metrics & Alerts"]
```

- **Request Flow:** Client → HTTPS/TLS → Rate Limiter → Auth/RBAC → Serializer Validation → `services.py` (DB transaction) → JSON response (`v1`).
- **Async Flow:** Mutating events enqueue idempotent Celery tasks across `critical` (OTP/payments/security), `default` (notifications/sync/search), `heavy` (OCR/AI eval/PDF/video/exports), and `moderation` (trust & safety).
- **Failure Isolation:** External provider outages degrade gracefully with clear status labels (never claiming live execution when unconfigured).

---

## 5. Final API & Frontend Screen Conventions
- **API Versioning:** Prefix `/api/v1/` with consistent `{ success, data, error, meta }` envelopes, cursor/page pagination, `Idempotency-Key` headers for payments/sync/submissions, strict DRF permissions per role, and OpenAPI schema generation. Full endpoint catalogues reside in `MASTER_API_ARCHITECTURE.md` and domain `*_API_DOCUMENTATION.md` files.
- **Frontend Screen Inventory (Web & Android):** Covers Splash/Onboarding, Auth (OTP/Email/OAuth/MFA), Student Dashboard, Exam Selection, Syllabus Navigator, AI Teacher, Question Bank/PYQ, Mock Tests/CBT, Answer Checker, Study Planner, Performance Analytics, Current Affairs, Digital Notes/Library, Video Learning, Live Classes, Community/Doubts, Parent Dashboard, Teacher Portal/Assignments, Admin Control Center, Global Search, Notifications, Subscription/Payment, Rewards/Referral/Affiliate, Help Center, Profile/Settings, Language & Accessibility Settings. Every screen enforces loading, empty, error, offline-tier, and responsive WCAG AA states. Full mappings reside in `STUDENT_UI_SPECIFICATION.md`, `SCREEN_COMPONENT_MAP.md`, and `DESIGN_SYSTEM.md`.
- **Role Navigation Maps:** Distinct route guards and menus for Student, Parent, Teacher, Subject Expert, Content Manager, Support Admin, Finance Admin, AI Manager, Moderator, Super Admin (plus Affiliate read/payout dashboard from Part 26). No role-inappropriate or dead routes permitted.

---

## 6. Repository Structure (VS Code on Windows Friendly)
```text
studyverse_ai/
├── backend/                 # Django + DRF modular monolith (26 apps + core + ai_core)
├── web/                     # React + TypeScript SPA (Student, Parent, Teacher, Admin)
├── android/                 # React Native + TypeScript app (Phase 18)
├── docs/                    # Consolidated specification & architecture docs
├── docker/                  # Dockerfiles & docker-compose.yml (local PG/Redis/MinIO)
├── scripts/                 # PowerShell & bash dev/migration/backup helpers
├── tests/                   # Cross-platform E2E & integration test suites
├── env/                     # .env.example templates (ZERO real secrets)
├── assets/                  # Static design assets & brand icons
└── README.md                # Quick-start guide
```

---

## 7. Implementation, AI, Security, QA & Operations Standards
- **Coding Standards:** Strict TypeScript & Python type hints, thin views/controllers, fat `services.py`, explicit DB transactions (`atomic()`), zero giant mixed-concern files, zero placeholder buttons for completed features.
- **AI Strategy:** Incremental rollout via `ai_core` adapter (local deterministic mock first → configured live provider). Mandatory syllabus RAG grounding, source citations, prompt versioning, token/cost logging, hard quotas, and owner-only chat isolation.
- **Security Release Gate:** Critical security defects block release (Argon2id, MFA for admins, backend-only Razorpay verification + HMAC webhooks, private signed URLs, upload validation, DPDP/child-safety consent, append-only audit logs, dependency scans).
- **Bug Fixing Workflow:** Record exact error → identify module → reproduce → root cause → check deps → minimal fix → targeted + regression tests → update docs & `CHANGELOG.md`.
- **Operating Cost Control:** Separate dev (local free tiers), launch (low-cost managed VPS/DB + metered AI/SMS), and scaling tiers. Configurable daily/monthly quotas & alerts — **never** promise unlimited AI or video streaming at zero cost.
- **Versioning & Release:** Semantic versioning (`v0.x` dev, `beta`, `v1.0` prod), separate API version, DB migration version, AI prompt version, and content version. Content publication stays decoupled from software releases.

---

## 8. Documentation Master Index
All **145 specification documents** reside in `studyverse_docs/` (core docs, Parts 4–29 domain specs, and Part 30 final blueprints including `FINAL_MASTER_SPECIFICATION.md`, `DATABASE_MASTER_REFERENCE.md`, `DATABASE_RELATIONSHIP_DIAGRAM.md`, `DATABASE_MIGRATION_PLAN.md`, `IMPLEMENTATION_PHASE_PLAN.md`, `FINAL_GAP_ANALYSIS.md`, `RELEASE_READINESS_CHECKLIST.md`, and `SETUP_GUIDE_WINDOWS.md`).

---

## 9. ZIP Delivery, Acceptance Gates & Handover
- Every completed implementation phase produces a clean versioned ZIP (e.g., `STUDYVERSE_AI_PHASE_01_FOUNDATION.zip`) containing source code, `.env.example`, lockfiles, README, migrations, tests, and updated docs — excluding secrets, caches, `node_modules`, and `venv`.
- A phase passes its **Acceptance Gate** only when required files exist, features work, migrations apply cleanly, permissions & UI states are verified, automated tests actually execute and pass, critical bugs are closed, and docs + ZIP are validated.
- **Do not write code until explicit user approval is given for Phase 1.**


---

## Addendum A — Centralized Admin API & Third-Party Integration Management System (`INTG-001`–`INTG-025`)
Full specs: `API_INTEGRATION_MANAGER.md` · `API_PROVIDER_CONFIGURATION_GUIDE.md` · `API_SECRET_SECURITY_POLICY.md` · `API_HEALTH_MONITORING.md` · `API_USAGE_AND_COST_MANAGEMENT.md` · `API_PROVIDER_SWITCHING_GUIDE.md`

- **Mandatory Architecture Addition:** Adds **`integrations` (L1 Platform Infrastructure)** below `ai_core`, `notifications`, `billing`, `search`, `moderation`, `video_learning`, and `localization` (**27 unified Django apps** total + `core` & `ai_core`).
- **17 Extensible Categories:** AI Models, AI Embeddings, SMS/OTP, Email, Google OAuth, Firebase, Payment Gateways, Cloud Storage, OCR, STT, TTS, Translation, Search, Video Processing, Video Streaming, Analytics/Monitoring, Other.
- **No Code Edits for Supported Switching:** Provider-specific schemas, safe Test Connection, manual & automatic fallback (**strict duplicate-action block on non-idempotent payment/financial actions**), encrypted backend secrets (never returned/logged/exported), 4 isolated environments (`dev`/`test`/`staging`/`prod`), emergency kill-switch/quarantine, estimated vs. billed cost tracking, and **12 Admin UI screens**.
- **Database & Tests:** **10 net-new entities** (#411–#420 → **420 canonical-numbered draft entities** before consolidation pass; consolidates w/ Part 18 `ExternalIntegrationConfig`); **13 planned test areas** (**729+ total planned, 0 executed**).
- **Status:** Integrated into Parts 18, 20, 21, 22, 24 & 29. Zero code written; awaiting explicit user approval for **Phase 1**.
