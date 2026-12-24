# STUDYVERSE AI — Integration Gap Analysis & Conflict Resolution Report (Parts 1–29)

**Version:** 0.1 (Part 29) · **Last Updated:** 2026-12-22

---

| Severity | Issue / Gap | Affected Modules | Proposed Resolution | Validation |
|---|---|---|---|---|
| **Critical** | Duplicate/overlapping DB models (~16 consolidation groups across 410 numbered entries) | `question_bank`, `analytics`, `notifications`, `moderation`, `billing`, `rewards`, `security`, `localization`, `offline` | Execute schema consolidation pass (`MASTER_DATABASE_ARCHITECTURE.md`) **before** writing initial Django migrations | Migration dry-run + ERD check |
| **Critical** | Role taxonomy split: Part 3 (9 roles, 5 admin sub-roles) vs. Part 18 (12 admin roles) + Part 26 (`Affiliate`) | `accounts`, `admin_center`, `rewards` | Map into 1 canonical RBAC enum + permission table | RBAC matrix unit tests |
| **High** | Live provider credentials & contracts not selected (SMS/DLT, Email, LLM, OCR, STT/TTS, Razorpay, S3, Video/Live, Moderation) | `ai_core`, `notifications`, `billing`, `video_learning`, `moderation` | Use provider adapters + mock/sandbox modes strictly labelled non-live until configured | Integration smoke tests |
| **High** | Regulatory/legal review pending (DPDP minor consent, RBI/NPCI/wallet/AutoPay, GST invoicing, TDS/KYC for payouts, CSAM escalation) | `security`, `billing`, `rewards`, `moderation` | Obtain professional legal/tax sign-off before enabling live cash/wallet/auto-renew/DM features | Launch readiness checklist |
| **High** | Numeric RPO/RTO & backup retention SLAs undefined | `admin_center`, `security` | Confirm target hosting tier and set numeric RPO/RTO before production | Restore drill test |
| **Medium** | Shared `ai_core` prompt/cost/context isolation contract needed before coding AI modules | `ai_teacher`, `answer_checker`, `support`, `moderation`, `personalization` | Define `ai_core` Python interface first in Phase 1 | Unit + prompt-injection tests |
| **Medium** | Offline storage encryption choices (Android SQLite / Web IndexedDB) & DRM licensing scope | `offline`, `video_learning` | Finalize SQLCipher/keystore & DRM vendor prior to offline module build | Real-device offline tests |
| **Medium** | Dual-approval thresholds for high-value refunds, payouts & DB restores | `billing`, `rewards`, `admin_center` | Set exact ₹ threshold & approver roles in `PlatformSetting` | Audit/workflow tests |
| **Low** | Filename aliases noted (`ANSWER_CHECKER_SPECIFICATION.md`, `PERFORMANCE_ANALYTICS_SPECIFICATION.md`, `SUBSCRIPTION_SYSTEM_SPECIFICATION.md`) | Docs | Keep canonical filenames and link cleanly in master index | Doc consistency check |

*No previously approved requirement was removed to resolve any conflict.*
