# STUDYVERSE AI — Payment & Subscription Database Design

**Version:** 0.1 (Part 21 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22  
**Precision:** Exact `Decimal` / integer minor units (paise) — **never** floating-point for currency.

---

## 17 Planned Entities (Canonical #300–#316)
300. `subscription_plans` (`SubscriptionPlan`) · 301. `subscription_features` (`SubscriptionFeature`) · 302. `subscriptions` (`Subscription`) · 303. `subscription_histories` (`SubscriptionHistory`) · 304. `payment_orders` (`PaymentOrder`) · 305. `payment_transactions` (`PaymentTransaction`) · 306. `payment_webhook_events` (`PaymentWebhookEvent` — unique `event_id`) · 307. `invoices` (`Invoice` — sequential unique number) · 308. `refund_requests` (`RefundRequest`) · 309. `refund_transactions` (`RefundTransaction`) · 310. `coupons` (`Coupon`) · 311. `coupon_redemptions` (`CouponRedemption`) · 312. `referrals` (`Referral`) · 313. `referral_rewards` (`ReferralReward`) · 314. `usage_quotas` (`UsageQuota`) · 315. `usage_records` (`UsageRecord`) · 316. `wallet_ledger` (`WalletLedger` — *conditional on legal/regulatory review before enabling*).

*Transaction & Audit Rules:* Atomic DB transactions on activation/refund; append-only financial ledger/history; soft-delete/retention aligned with tax law (no hard-deleting finalized invoices/transactions).
