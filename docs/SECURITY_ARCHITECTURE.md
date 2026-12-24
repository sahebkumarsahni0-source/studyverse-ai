# STUDYVERSE AI — Cybersecurity & Defence-in-Depth Architecture

**Version:** 0.1 (Part 22 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22 · **Phase:** Phase 0 (No Code Written; Not Yet Tested)

---

## 1. Layered Defence-in-Depth
Centralized security policies enforced across all 11 layers: Frontend (React + TS), Mobile (React Native), API Layer (Django/DRF), PostgreSQL, Private Object Storage, AI Services, Celery/Redis Workers, Payment Integration (Part 21), Admin Control Center (Part 18), Notification System (Part 20), and Deployment Infrastructure. Frontend checks are UX only; backend enforces all security.

## 2. Authentication, MFA, RBAC & Admin Protection
- Argon2id password hashing, expiring OTPs with attempt limits, rate limits, brute-force lockouts, token rotation, anti-enumeration error responses, device/session visibility & revocation.
- Optional/policy-required MFA (Email OTP, Phone OTP, Authenticator TOTP, Passkeys where supported); mandatory stronger MFA + step-up verification for privileged admin operations.
- Least-privilege RBAC across all platform & 12 admin roles; never trust frontend-supplied role claims.

## 3. Data, Encryption & Supply-Chain Protection
- TLS in transit, encryption at rest, encrypted backups, sensitive-field encryption where justified, backend secret manager (zero secrets in Git/ZIP/frontend/APK).
- Dependency lockfiles, vulnerability scanning, secret scanning, code review, and signed release builds (never claim an APK is impossible to reverse engineer).

## 4. Security Entities (Part 22 Consolidation View)
Proposed: `SecurityEvent`, `SecurityAlert`, `AuditLog`, `LoginSession`, `DeviceSession`, `MFAConfiguration`, `ConsentRecord`, `PrivacyRequest`, `DataDeletionRequest`, `SecurityIncident`, `RiskAssessment`, `SecurityConfiguration`, `ProviderCredentialReference`.
*(Consolidated cleanly with Parts 3/18: reuses `LoginSession`, `AdminMFA`, `AdminAuditLog`, `AdminSecurityAlert`, `DataRequest`; adds 5 genuinely net-new entities #317–#321 → **321 canonical-numbered planned DB entities** before final migration pass.)*
