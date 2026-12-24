# STUDYVERSE AI — Subscription, Membership, Payment, Billing & Revenue Specification

**Version:** 0.1 (Part 21 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22  
**Phase:** Phase 0 — Specification Collection (No Application Code Written)  
**Status:** Design draft only — no payment gateway connected or live transactions enabled.  
**Preserved Requirements:** Parts 1–20 fully preserved.

---

## Critical Rules
1. Zero coding yet; wait for **Part 22** before architecture sign-off/implementation.
2. Backend-only payment verification (signature + amount + currency + order identity). **Never** activate a paid subscription on frontend success alone.
3. Never store raw card numbers, CVVs, UPI PINs, or banking passwords.
4. Keep prices, taxes, limits, durations, and plan features configurable by authorized admins (no hardcoded limits or misleading "unlimited" claims).
5. Clearly disclose taxes, recurring payment terms, and refund eligibility before user consent.

---

## 1. Membership Tiers & Durations
- **Tiers (configurable):** `Free`, `Pro`, `Premium`.
- **Durations:** Monthly, Quarterly, Half-yearly, Yearly, Custom (where permitted).
- **Pricing Transparency:** Final payable amount shown pre-checkout with explicit tax-inclusive vs. tax-exclusive breakdown.
- **Comparison Page:** Real limits (AI usage, mock tests, answer checks, analytics, course access, validity); zero fake/misleading marketing.

## 2. Subscription Lifecycle & Plan Changes
- **Statuses (9):** `Pending`, `Active`, `Expiring Soon`, `Expired`, `Cancelled`, `Suspended`, `Payment Failed`, `Refund Pending`, `Refunded`.
- **Upgrades / Downgrades:** Free↔Pro↔Premium, proration/difference calculation, zero double-charging, clear effective-date disclosure, historical `SubscriptionHistory` preserved.
- **Auto-Renewal:** Opt-in explicit consent with recurring terms, next renewal date, cancel controls, failed-renewal handling.

## 3. Coupons, Referrals & Optional Credits
- **Coupons:** %, fixed, first-purchase, time-limited, exam-specific, referral, campaign codes; backend-validated limits, dates, min spend, eligible plans, per-user & campaign caps.
- **Referrals (optional):** Unique code, verified backend purchase trigger only, fraud checks, configurable rewards.
- **Wallet / Credits (strict separation):** Refundable money ≠ promotional credits ≠ AI usage credits ≠ referral rewards ≠ subscription benefits. No unauthorized stored-value deposit/withdrawal/money-transfer facility; Indian regulatory review required before enabling any wallet.

## 4. Usage Limits, Billing, Refunds & Failed Payments
- **Backend Quotas (`UsageQuota`/`UsageRecord`):** Daily/monthly AI Qs, image/PDF analysis, voice, answer checking, mock tests, advanced analytics. Never reset/bypass via client edits.
- **Invoices:** Sequential auditable invoice numbering, student billing info, plan, purchase date, validity, tax breakdown (never fabricate tax registrations), payment ref/status, private PDF download.
- **Refunds:** Request → reason → eligibility check → admin review → approve/reject → provider initiation → confirmation → completion. Clear impact on validity & promo credits.
- **Failed / Pending Payments:** Timeouts, drops, duplicate attempts, delayed webhooks, closed frontend — safe reconciliation; never blindly retry a charge.

## 5. Student, Admin & Finance Dashboards
- **Student Membership Dashboard:** Plan, status, dates, renewal, benefits, consumed vs. remaining limits, upgrade, payment/invoice history, cancel/refund options.
- **Admin & Finance Analytics:** Plan/coupon/campaign CRUD, transaction/refund review, gross vs. net revenue, refunds, active/new/expired/renewal stats, coupon usage, failed payments. Strictly distinguishes **collected** vs. **pending** funds; unverified transactions never counted as revenue.

## 6. Cross-Module Integration (20 Modules)
Auth, Student Profiles, AI Teacher, Question Bank, Important Q Intelligence, Mock Tests, AI Answer Checker, Study Planner, Revision System, Performance Analytics, Current Affairs, Notes/Formula Book, Video Learning, Live Classes, Community, Parent Dashboard, Teacher Portal, Admin Control Center, Notification System (Part 20), Global Search (Part 19).

---

## Parts 1–21 Review & Unresolved Decisions
- **Schema Check:** Adds 17 planned billing/subscription entities (#300–#316 → **316 canonical-numbered planned entities** before ~20+ noted consolidations across Parts 5–21; `WalletLedger` conditional on legal review).
- **Planned Tests:** **24 planned tests** added (**566+ total planned; 0 executed**).
- **Unresolved Decisions:** Final India payment gateway credentials (Razorpay vs. alternative), GST/tax registration & invoicing format, auto-renewal mandate scope (UPI AutoPay/e-Mandate), exact proration & refund policy window, whether optional `WalletLedger` / Referral program ships in v1, and professional legal review of RBI/NPCI/tax/DPDP obligations prior to launch.

---

## Part 26 Cross-Reference — Rewards, Wallet & Affiliate Separation
- Integrates 5 strictly separated balances (`Learning Points`, `Promotional Credits`, `Referral Rewards`, `Affiliate Commission`, `Refund Balance`) with `RewardLedger`, refund clawbacks on commissions, and KYC/tax-reviewed affiliate payouts.
