# STUDYVERSE AI — API Secret Security Policy (Addendum A)

**Version:** 1.0-spec · **Last Updated:** 2026-12-22 · **Aligns With:** Part 22 Cybersecurity

---

## 1. Mandatory Secret Rules
- **Encrypted at Rest:** All API keys, secrets, client secrets, and webhook signing keys are encrypted in backend storage (`IntegrationSecretReference`) using a master encryption key stored **outside** source code and database (KMS / vault / isolated environment secret).
- **Never Returned to Frontend:** APIs never return plaintext secrets to browser/React/Android clients. Admin UI shows masked values only (e.g., `••••••••3a9f`).
- **Never Logged or Exported:** Structured logging, error traces, configuration exports, and `IntegrationConfigurationVersion` / `IntegrationAuditLog` scrub all secret fields automatically.
- **Zero Client Storage:** Never store provider secrets in browser `localStorage`, `sessionStorage`, frontend JS bundles, or public git repositories/ZIPs.
- **Environment Isolation:** `development`, `testing`, `staging`, and `production` secrets remain strictly isolated; production secret updates require privileged permission + MFA step-up (and optional dual approval).

## 2. Secret Rotation & Failure Handling
- Support zero-downtime rotation: store new secret version → validate via safe Test Connection → promote version → keep previous version briefly marked `retiring` for rapid rollback → securely purge after confirmation.
- If encryption/decryption fails, fail closed (do not fall back to plaintext storage or expose raw exceptions).

## 3. Planned Security Test Matrix (0 Executed)
Secret masking check · Encryption at rest verification · Log/export scrubbing · Unauthorized role rejection · Cross-environment key leakage block · Rollback without plaintext exposure · Secret rotation & compromised-key emergency disable.
