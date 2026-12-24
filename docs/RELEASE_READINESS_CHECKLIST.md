# STUDYVERSE AI — Release Readiness Checklist

**Version:** 1.0-spec (Part 30) · **Last Updated:** 2026-12-22  
**Current State:** Pre-development (**0 items completed in code; 0 tests executed**).

---

## A. Pre-Coding Gate (Before Phase 1)
- [x] Parts 1–30 specifications documented (**145 docs**)
- [ ] User approval of canonical RBAC taxonomy (`GAP-002`)
- [ ] User approval of 16 DB consolidation groups (`GAP-001`)
- [ ] Explicit user approval to begin **Phase 1: Project Foundation**

## B. Security & Privacy Release Gate (Blocks Production)
- [ ] Argon2id password hashing, MFA for admins, step-up verification
- [ ] Backend-only authorization on every API endpoint (RBAC + object ownership)
- [ ] Rate limiting, CSRF/CORS hardening, strict upload validation & private signed URLs
- [ ] Zero raw card/CVV/UPI PIN storage; backend-only Razorpay verification + HMAC webhooks
- [ ] DPDP / minor consent flows & parent-student revocable links
- [ ] Append-only `AuditLog`, secret management (zero keys in repo/ZIP), encrypted verified backups
- [ ] Dependency vulnerability scan & OWASP ASVS/MASVS checks executed

## C. Quality Assurance & Testing Gate
- [ ] Unit, integration, API, UI, permission & regression tests executed (**not just written**)
- [ ] Cross-browser & real-device Android tests completed
- [ ] Accessibility (WCAG AA) & HI/EN/Hinglish Unicode/font rendering tests completed
- [ ] Razorpay sandbox payment, webhook replay & refund tests completed
- [ ] Backup restore drill & load/performance baseline executed
- [ ] Critical & High severity bugs closed and verified in `CHANGELOG.md`

## D. Content, Operations & Cost Readiness Gate
- [ ] Honest content coverage matrix published (no claim of complete content for every Indian exam)
- [ ] Verified PYQs, answer keys & sources clearly separated from AI-generated questions
- [ ] Numeric RPO/RTO & backup retention SLAs configured
- [ ] AI token, SMS, email, storage & video cost caps + alerts enabled
- [ ] Legal/CA review completed for GST, TDS/KYC payouts, AutoPay & CSAM escalation
- [ ] Monitoring, structured logging, health checks & Celery DLQ alerts active
