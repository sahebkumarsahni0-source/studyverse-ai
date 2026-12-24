# STUDYVERSE AI — Admin Security Specification

**Version:** 0.1 (Part 18 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22

---

## 1. Separate Admin Authentication Flow
- Dedicated admin auth surface (isolated from student/parent login routes and cookies/sessions).
- Email + strong password (Argon2id/bcrypt hashed; zero plaintext secrets).
- Mandatory **MFA** (TOTP / hardware key / authenticator app; backup recovery codes hashed once).
- Configurable short session lifetime + idle timeout + explicit token revocation.
- Per-device `AdminSession` listing with remote revoke and **logout all devices**.
- Brute-force protection: rate limits, exponential backoff, `AdminLoginAttempt` logging, temporary account lockout.
- Suspicious login detection (new device/IP/geo/impossible travel/unusual hours) triggering alerts.
- Step-up verification (re-auth + MFA) before high-risk actions: role/permission edits, refunds, DB restore, bulk PII export, security-setting updates, mass account suspension.

## 2. Backend Enforcement & Anti-Escalation
- Every admin API validates: active session → MFA verified → account state `ACTIVE` → explicit `AdminPermission` code → object/scope constraints → audit context.
- Frontend never holds admin credentials, API keys, or authorisation logic.
- Role assignments cannot be self-modified; creating/modifying `Super Admin` requires dual-approval or break-glass policy.

## 3. Immutable Audit Trail & Security Alerts
- Append-only `AdminAuditLog` (admin ID, action, target resource, timestamp, redacted old/new snapshot, reason, request/correlation ID, IP/device summary).
- Zero `UPDATE`/`DELETE` endpoints for audit logs; database-level write-once posture recommended.
- `AdminSecurityAlert` monitors failed logins, privilege changes, abnormal API bursts, takeover signals, unusual exports, repeated payment failures, and AI abuse.
- Emergency controls: session revocation, account lockdown, temporary permission freeze, and documented post-incident review for break-glass access.

## 4. Operational Confidentiality
- Logs, alerts, and system-health error summaries must strip passwords, OTPs, tokens, card numbers, provider keys, and private student content.
