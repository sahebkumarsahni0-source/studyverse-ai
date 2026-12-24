# STUDYVERSE AI — Implementation Phase Plan & Dependency Map

**Version:** 1.0-spec (Part 30) · **Last Updated:** 2026-12-22  
**Status:** Planned (zero phases started; awaiting explicit user approval to begin Phase 1).

---

## 1. 20-Phase Controlled Implementation Roadmap
| Phase | Scope | Depends On | Key External Creds / Paid Deps |
|---|---|---|---|
| **Phase 1** | Project foundation, repo structure, Docker/env templates, VS Code Windows setup | User approval | None (local) |
| **Phase 2** | Backend foundation (Django + DRF), PostgreSQL + `pgvector`, Redis, Celery skeleton, `core`/`security`/`localization` | Phase 1 | None (local) |
| **Phase 3** | Authentication, Custom `User`, canonical RBAC, profiles, OTP/Email/OAuth adapters | Phase 2 | Optional: Google OAuth, SMS/DLT, Email |
| **Phase 4** | React + TypeScript web foundation, design system, WCAG AA shell, navigation | Phase 3 | None (local) |
| **Phase 5** | Student dashboard, 10-category exam catalogue & 25-field versioned syllabus | Phase 4 | None (local) |
| **Phase 6** | Question Bank & verified PYQ separation + review pipeline | Phase 5 | None (local) |
| **Phase 7** | Mock Test & CBT simulator (server-authoritative timer, `Decimal` scoring) | Phase 6 | None (local) |
| **Phase 8** | `ai_core` adapter + AI Teacher (syllabus RAG, 8-part explanations, mock mode first) | Phase 6 | Live LLM/Embedding keys (optional for dev) |
| **Phase 9** | AI Answer Checker (handwritten OCR + rubrics) & Exam Intelligence | Phase 8 | OCR provider keys (optional for dev) |
| **Phase 10** | Study Planner, spaced repetition & Performance Analytics | Phases 7–9 | None (local) |
| **Phase 11** | Current Affairs, Digital Notes/Formula Book & Video Learning | Phase 5 | Video CDN/DRM (optional for dev) |
| **Phase 12** | Community/Doubt Solving & Teacher Portal/Assignments | Phases 6, 11 | None (local) |
| **Phase 13** | Parent Dashboard (consent-linked) & Admin Control Center (MFA, RBAC) | Phases 3, 12 | None (local) |
| **Phase 14** | Subscription, Razorpay Payments, Rewards/Affiliate & Notifications | Phase 13 | Razorpay Test/Live, FCM, DLT SMS, Email |
| **Phase 15** | Offline Learning, SQLite/IndexedDB sync & Download Manager | Phases 6, 11, 14 | DRM vendor (optional) |
| **Phase 16** | Personalization, Full Localization & Accessibility hardening | Phases 10, 14 | Translation API (optional) |
| **Phase 17** | Moderation, Help Center/Support & Security hardening | Phases 12–16 | Moderation provider (optional) |
| **Phase 18** | React Native + TypeScript Android application | Phases 3–17 APIs | Play Store fee at publish |
| **Phase 19** | Cross-platform integration, E2E, load, accessibility, backup & payment sandbox QA | Phase 18 | Sandbox keys |
| **Phase 20** | Deployment preparation, monitoring, legal sign-off & production release | Phase 19 | Production cloud, live creds |

*Parallel Opportunities:* After Phase 4, Phase 11 (Content/Notes) can run alongside Phases 6–7 once Phase 5 (`exams`) is complete. Phase 13 Admin scaffolding can begin after Phase 3 RBAC stabilizes.

---

## 2. Recommended First Phase: **Phase 1 — Project Foundation**
**Exact Deliverables (`STUDYVERSE_AI_PHASE_01_FOUNDATION.zip`):**
- Clean repository skeleton (`backend/`, `web/`, `android/`, `docs/`, `docker/`, `scripts/`, `tests/`, `env/`, `assets/`, `README.md`)
- `env/.env.example` templates (zero real secrets) for backend, web, and Docker
- `docker/docker-compose.yml` for local PostgreSQL (+ `pgvector`), Redis, and MinIO (S3-compatible)
- PowerShell helper scripts & updated `SETUP_GUIDE_WINDOWS.md`
- Python/Node version lock policy files (no business logic yet)

**Required Tests for Phase 1:**
- Verify directory layout matches specification
- Verify `.env.example` contains zero real secrets or credentials
- Verify `docker compose config` parses cleanly
- Verify README PowerShell commands match actual filenames

**ZIP Handover Rule:**
Every completed phase ZIP contains code, `.env.example`, lockfiles, migrations, tests, docs, and README — excluding secrets, `venv`, `node_modules`, caches, and real user data.

---

## 3. Universal Phase Acceptance Gate
A phase is marked complete **only** when:
1. Required files & features exist and run (no placeholder buttons for completed items).
2. Database migrations apply forward and backward cleanly.
3. Backend permissions & role boundaries are tested.
4. UI loading/empty/error states are verified.
5. Automated tests are executed with actual results logged in `TEST_REPORT.md`.
6. Critical bugs are fixed and documented in `CHANGELOG.md`.
7. Docs are updated and the phase ZIP is validated.


---

## Addendum A Integration Across Phases
- **Phase 2 (Backend Foundation):** Establish `integrations` app skeleton (L1), encrypted secret storage interface (`IntegrationSecretReference`), and `dev`/`test`/`staging`/`prod` environment isolation.
- **Phase 3 (Auth/RBAC):** Add the 8 granular `integrations.*` permissions to the canonical RBAC enum (MFA step-up on `integrations.replace_secrets` and emergency controls).
- **Phase 8–9 (`ai_core` / AI Teacher / OCR):** Route LLM, embedding, OCR, STT & TTS adapters exclusively through `integrations` (`IntegrationModuleMapping`).
- **Phase 13 (Admin Control Center):** Build the 12 dedicated **API & Integration Manager** UI screens wired to real backend actions (zero decorative controls).
- **Phase 14 (Payments/Notifications):** Route Razorpay, FCM, Email & DLT SMS through `integrations` with **strict no-blind-auto-fallback** on non-idempotent payment/financial operations.
- **Phase 17 (Security & Hardening):** Execute all 13 Addendum A test areas (masking, encryption, scrubbing, cross-env leakage, outage fallback, rollback).
