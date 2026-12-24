# STUDYVERSE AI — Payment Security & Compliance Guide

**Version:** 0.1 (Part 21 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22

---

## Mandatory Security Controls
1. Backend-only price calculation, coupon validation, signature verification, amount/currency matching, and activation.
2. Webhook HMAC verification + unique `event_id` idempotency.
3. Zero storage/logging/display of full card numbers, CVVs, UPI PINs, or banking passwords.
4. `Finance Admin` / `Super Admin` RBAC + step-up MFA + immutable `AdminAuditLog` for refunds and sensitive billing changes (no unauthorized manual payment confirmation).
5. Rate limiting, fraud/referral abuse checks, private invoice ACL, and push-notification redaction (Part 20).

## Compliance Note (Pre-Launch Review Required)
Before production launch, assess applicable **RBI**, **NPCI**, **GST/tax**, **consumer-protection**, **payment-gateway**, and **DPDP** obligations with qualified legal/tax professionals (especially before enabling auto-renewal mandates or any stored-value wallet).
