# STUDYVERSE AI — Payment & Subscription API Documentation (Planned)

**Version:** 0.1 (Part 21 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22 · **Base Prefix:** `/api/v1/billing/`

---

## Student Endpoints
- `GET /api/v1/billing/plans/` & `GET plans/{id}/` — Public configurable plans & comparison
- `POST /api/v1/billing/coupons/validate/` — Backend coupon validation & preview
- `POST /api/v1/billing/orders/` — Create server-priced `PaymentOrder` (idempotency key required)
- `POST /api/v1/billing/verify/` — Verify payment signature, amount, currency & activate
- `GET /api/v1/billing/orders/{id}/status/` — Reconciled payment status check
- `GET /api/v1/billing/subscription/` — Current membership, benefits, expiry & renewal
- `POST /api/v1/billing/subscription/upgrade/` & `downgrade/` & `renew/` & `cancel-renewal/`
- `GET /api/v1/billing/payments/` — Private payment history
- `GET /api/v1/billing/invoices/` & `GET invoices/{id}/download/` — Secure invoice PDF
- `POST /api/v1/billing/refunds/` & `GET refunds/` — Refund request & status
- `GET /api/v1/billing/usage/` — Current quota limits & consumed usage

## Webhook & Admin Endpoints
- `POST /api/v1/webhooks/payments/{provider}/` — Signature-verified, idempotent webhook receiver
- `/api/v1/admin/billing/`: `plans/`, `coupons/`, `transactions/`, `refunds/`, `subscriptions/`, `campaigns/`, `analytics/revenue/` (`Finance Admin` / `Super Admin` RBAC + audit log)
