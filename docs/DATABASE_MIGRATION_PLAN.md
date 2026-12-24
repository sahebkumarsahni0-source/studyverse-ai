# STUDYVERSE AI — Database Migration Plan

**Version:** 1.0-spec (Part 30) · **Last Updated:** 2026-12-22  
**Status:** Pre-implementation plan (zero migration files generated yet).

---

## 1. Pre-Migration Gate (Mandatory)
Before generating any Django `0001_initial.py` migration:
1. Finalize the **16 schema consolidation groups** (`MASTER_DATABASE_ARCHITECTURE.md`).
2. Reconcile the **canonical RBAC role enum** (Part 3 + Part 18 admin roles + Part 26 `Affiliate`).
3. Confirm PK strategy (`UUID` vs `BigAutoField`) and UTF-8 / `pgvector` extension availability on local PostgreSQL.

## 2. Ordered Migration Waves (Aligned With Development Phases)
| Wave | Phase | Apps Migrated | Dependency Prerequisite |
|---|---|---|---|
| Wave 1 | Phase 2 | `core`, `security`, `localization` | PostgreSQL + `pgvector` running |
| Wave 2 | Phase 3 | `accounts` (Custom `User`, Roles, Profiles, `DeviceRegistry`) | Wave 1 (`AUTH_USER_MODEL` locked before first migrate!) |
| Wave 3 | Phase 5 | `exams` (10 categories, 25-field versioned configs, syllabus tree) | Wave 2 |
| Wave 4 | Phase 6 | `question_bank` (separated PYQ / Teacher / AI models) | Wave 3 |
| Wave 5 | Phase 7 | `mock_tests` (frozen attempt snapshots, `Decimal` scoring) | Wave 4 |
| Wave 6 | Phase 8–9 | `ai_core`, `ai_teacher`, `answer_checker`, `exam_intelligence` | Wave 4 + `pgvector` |
| Wave 7 | Phase 10–11 | `analytics`, `study_planner`, `current_affairs`, `notes`, `video_learning` | Waves 3–6 |
| Wave 8 | Phase 12–13 | `community`, `portals`, `admin_center` | Waves 2–7 |
| Wave 9 | Phase 14 | `billing`, `rewards`, `notifications` | Wave 2 + financial ledger constraints |
| Wave 10 | Phase 15–17 | `offline`, `personalization`, `search`, `moderation`, `support` | Waves 1–9 |

## 3. Safe Production Migration Rules
- **Expand-and-Contract:** Add nullable columns first → backfill via data migration/Celery → switch code → add `NOT NULL`/constraints later.
- **Backward Compatibility:** Keep API responses compatible during rolling deploys.
- **Financial & Audit Safety:** Never write destructive migrations touching finalized `Invoice`, `PaymentTransaction`, `RewardLedger`, or `AuditLog` tables.
- **Rollback Plan:** Every release documents its reverse migration command (`migrate <app> <prev>`) and verified pre-migration PostgreSQL backup snapshot.
- **Test Rule:** Test every migration forward, backward, and on a clean empty database in CI before merging.
