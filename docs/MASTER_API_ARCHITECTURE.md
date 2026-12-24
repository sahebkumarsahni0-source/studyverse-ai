# STUDYVERSE AI — Master API Architecture

**Version:** 0.1 (Part 29) · **Last Updated:** 2026-12-22 · **Base Prefix:** `/api/v1/`

---

## Global Standards
- **Response Envelope:** Consistent `{ data, meta, request_id }` on success; `{ error: { code, message, field_errors }, request_id }` on failure.
- **Pagination:** Default cursor/page (`page`, `page_size` capped server-side).
- **Access Classes:** Public (plans, published catalogue/help), Authenticated User, Student-only, Parent-only (consent-gated), Teacher-only (class-scoped), Affiliate-only, Admin-only (12 RBAC roles + separate MFA session), Webhook (HMAC-verified).
- **Safety:** Idempotency keys on financial, sync, submission, and bulk mutations; rate limits per user/account/IP; API versioning; strict serializers preventing mass assignment.
