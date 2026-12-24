# STUDYVERSE AI — Centralized Admin API & Third-Party Integration Manager (Addendum A)

**Version:** 1.0-spec (Addendum A) · **Last Updated:** 2026-12-22  
**Status:** Specification Complete · **Code Written:** None · **Tests Executed:** 0  
**Integrates With:** Parts 18 (Admin Control Center), 20 (Notifications), 21 (Payments/Billing), 22 (Cybersecurity), 24 (Support), 29 (Master Integration).

---

## 1. Main Objective & Architectural Placement
Provide a **single centralized Admin Control Center module (`integrations` — L1 Platform Infrastructure)** to add, configure, test, switch, monitor, rotate secrets, and enable/disable supported third-party APIs **without editing application source code**.
- **Layer:** **L1** (below `ai_core`, `notifications`, `billing`, `search`, `moderation`, `video_learning`, `localization`).
- **Rule:** Application modules call stable adapter interfaces (`integrations/services.py`), never hard-coded vendor SDKs or plaintext API keys.
- **Honesty Rule:** If a new vendor lacks a compatible adapter, the UI explicitly displays *"Adapter not yet implemented — requires backend adapter code"* rather than pretending an API key alone activates it.

## 2. 17 Supported Integration Categories (Extensible)
AI Model APIs · AI Embedding APIs · SMS & OTP APIs · Email APIs · Google OAuth APIs · Firebase APIs · Payment Gateway APIs · Cloud Storage APIs · OCR APIs · Speech-to-Text APIs · Text-to-Speech APIs · Translation APIs · Search APIs · Video Processing APIs · Video Streaming APIs · Analytics & Monitoring APIs · Other Configurable External Integrations.

## 3. Canonical Database Entities (10 Entities — #411–#420)
1. `IntegrationCategory` — category metadata, extensibility flag, default safety rules.
2. `IntegrationProvider` — vendor registry, adapter key, supported schema JSON, capabilities (fallback-safe flag, idempotency flag).
3. `IntegrationEnvironment` — isolated `development`, `testing`, `staging`, `production` scopes.
4. `IntegrationConfiguration` — provider instance config (non-secret JSON), endpoint, model, region, priority, primary/secondary flags, retry/timeout policy, enabled/quarantined state.
5. `IntegrationSecretReference` — encrypted secret blob + KMS/master-key reference ID, key version, masked display suffix (never plaintext).
6. `IntegrationModuleMapping` — explicit map of which platform modules (`ai_teacher`, `notifications`, `billing`, etc.) depend on each integration.
7. `IntegrationHealthCheck` — last check timestamp, status (`Healthy`, `Degraded`, `Unavailable`, `Disabled`, `Not configured`, `Authentication error`), response ms, error code.
8. `IntegrationUsageLog` — aggregated request counts, success/fail counts, latency, tokens, rate-limit hits, **estimated cost** (explicitly labelled estimated vs. billed).
9. `IntegrationConfigurationVersion` — immutable snapshot (non-secret fields + masked secret version ref), actor, timestamp, outcome, rollback target.
10. `IntegrationAuditLog` — append-only log for secret rotations, emergency disables, primary switches, and environment promotions (zero plaintext secrets).

*Consolidation Note:* Absorbs/aligns with Part 18 `ExternalIntegrationConfig` and supplies credentials/endpoints to Part 5/18 `AIProvider`/`AIModelConfiguration` inside `ai_core`.

## 4. Granular RBAC Permissions
Separated into 8 explicit permissions (mapped into canonical Part 3/18 RBAC enum):
- `integrations.view`
- `integrations.add`
- `integrations.edit_config`
- `integrations.replace_secrets` *(Super Admin or explicitly delegated privileged role + MFA step-up)*
- `integrations.test_connection`
- `integrations.toggle_enabled`
- `integrations.change_primary`
- `integrations.delete_archive` *(blocks deletion if active dependent modules exist unless safely reassigned)*

## 5. Admin UI Screens (12 Dedicated Screens)
1. API Overview · 2. All Integrations · 3. Add Integration · 4. Edit Integration · 5. Integration Details · 6. Test Connection · 7. Provider Selection · 8. Usage & Cost · 9. Health Monitoring · 10. Version History · 11. Audit Logs · 12. Environment Configuration.  
Every control must be wired to a real backend action (zero decorative/fake buttons).

## 6. Emergency Controls
Instant disable (compromised key) · Switch primary provider · Temporarily disable AI service · Apply emergency usage cap · Quarantine failing integration — all MFA-protected and written to `IntegrationAuditLog`.
