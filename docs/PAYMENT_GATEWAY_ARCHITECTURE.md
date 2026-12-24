# STUDYVERSE AI — Payment Gateway Architecture (India-First Adapter)

**Version:** 0.1 (Part 21 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22 · **Status:** No live gateway connected.

---

## 1. Adapter Pattern
- Primary India-focused candidate: **Razorpay** (adapter interface keeps Stripe/Cashfree/PhonePe/PayU swappable later).
- Supported methods (subject to merchant account & transaction eligibility): UPI, debit/credit cards, net banking, supported wallets.

## 2. 12-Step Verified Payment Flow
1. Student selects plan → 2. Backend validates plan & coupon → 3. Backend computes final payable amount & tax → 4. Backend creates `PaymentOrder` with gateway → 5. Frontend launches official checkout → 6. User completes payment → 7. Gateway returns callback → 8. Backend verifies cryptographic signature & fetches gateway status → 9. Backend checks exact amount, currency & order ID → 10. Backend records `PaymentTransaction` → 11. Backend activates `Subscription` (idempotently) → 12. Part 20 confirmation notification sent.

## 3. Webhook Processing & Reconciliation
- Verify webhook HMAC signature on raw body before parsing.
- Deduplicate via `PaymentWebhookEvent.event_id` (unique constraint).
- Handle: `payment.authorized`, `payment.captured`, `payment.failed`, `refund.initiated`, `refund.processed`, subscription renewal events.
- Periodic reconciliation job checks stuck `Pending` orders against gateway API; **never** blindly retries a charge.
