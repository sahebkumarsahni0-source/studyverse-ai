# STUDYVERSE AI — Final Gap Analysis & Decision Register (Parts 1–30)

**Version:** 1.0-spec (Part 30) · **Last Updated:** 2026-12-22  
**Rule:** No previously approved requirement was removed or silently altered. All unresolved product, legal, or financial decisions require explicit user approval.

---

| ID | Priority | Category | Issue / Conflict / Risk | Affected Modules | Recommended Resolution | User Approval Required? |
|---|---|---|---|---|---|---|
| `GAP-001` | **Critical** | DB Conflict | 16 overlapping/duplicate model groups (~24 proposals across 410 draft entries) | `question_bank`, `analytics`, `notifications`, `moderation`, `billing`, `rewards`, `security`, `localization`, `offline` | Run schema consolidation pass per `MASTER_DATABASE_ARCHITECTURE.md` before writing initial Django migrations | Yes (before Phase 2) |
| `GAP-002` | **Critical** | RBAC Conflict | Role taxonomy split: Part 3 (9 roles, 5 admin sub-roles) vs. Part 18 (12 admin roles) + Part 26 (`Affiliate`) | `accounts`, `admin_center`, `rewards` | Map into 1 canonical RBAC enum + permission table | Yes (before Phase 3) |
| `GAP-003` | **High** | Integrations | Live provider contracts & API keys not selected (LLM, OCR, STT/TTS, SMS/DLT, Email, Razorpay, S3, Video/DRM, Moderation) | `ai_core`, `notifications`, `billing`, `video_learning`, `moderation` | Build provider adapters with clearly labelled local mock/sandbox modes until live keys are provided | Yes (before live rollout) |
| `GAP-004` | **High** | Legal / Tax | Regulatory review pending (DPDP Act minor consent, RBI/NPCI/wallet/AutoPay, GST invoicing, TDS/KYC payouts, CSAM escalation) | `security`, `billing`, `rewards`, `moderation` | Obtain legal & CA/tax sign-off prior to enabling live cash, wallet, AutoPay, payouts, or unrestricted DMs | Yes (before production) |
| `GAP-005` | **High** | Ops / DR | Numeric RPO/RTO & backup retention SLAs undefined | `admin_center`, `security` | Confirm target hosting tier & define numeric RPO/RTO before production launch | Yes (before Phase 20) |
| `GAP-006` | **High** | Content | Verified educational content not yet authored/licensed for all 10 Indian exam categories | `exams`, `question_bank`, `current_affairs`, `video_learning` | Launch with curated subset of verified exams/PYQs; keep content coverage matrix honest | Yes (launch scope) |
| `GAP-007` | **Medium** | AI Contract | Shared `ai_core` prompt/cost/context isolation contract needed before coding AI features | `ai_teacher`, `answer_checker`, `support`, `moderation`, `personalization` | Define `ai_core` Python interface first in Phase 8 | No (technical) |
| `GAP-008` | **Medium** | Offline / DRM | Local SQLite/IndexedDB encryption (e.g., SQLCipher/keystore) & DRM vendor not finalized | `offline`, `video_learning` | Finalize prior to Phase 15 | Yes (before Phase 15) |
| `GAP-009` | **Medium** | Finance Governance | Dual-approval ₹ thresholds for high-value refunds, payouts & DB restores not set | `billing`, `rewards`, `admin_center` | Set exact ₹ values & approver roles in `PlatformSetting` | Yes (before Phase 14) |
| `GAP-010` | **Medium** | Cost Control | Monthly AI token, SMS, storage & video streaming budgets not yet set | `ai_core`, `notifications`, `video_learning` | Configure hard caps & alerts per tier before live beta | Yes (before beta) |
| `GAP-011` | **Low** | Documentation | Legacy filename aliases (`ANSWER_CHECKER_SPECIFICATION.md`, `PERFORMANCE_ANALYTICS_SPECIFICATION.md`, `SUBSCRIPTION_SYSTEM_SPECIFICATION.md`) | `docs/` | Maintain canonical filenames linked cleanly from master index | No |
