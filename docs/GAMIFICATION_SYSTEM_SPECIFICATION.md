# STUDYVERSE AI — Gamification, Student Rewards, Referral, Affiliate & Leaderboard Specification

**Version:** 0.1 (Part 26 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22 · **Phase:** Phase 0 (No Application Code Written)  
**Status:** Design draft only — reward/affiliate/leaderboard systems not yet implemented.  
**Preserved Requirements:** Parts 1–25 fully preserved.

---

## Critical Rules
1. Zero coding yet; wait for **Part 27** before architecture sign-off/implementation.
2. Rewards must encourage **genuine learning**, not meaningless clicks or addictive app-open time.
3. Prevent fake accounts, referral fraud, and leaderboard manipulation (risk scoring + manual review — never auto-ban solely because two legitimate users share a device/network).
4. Strictly separate **5 balance types**: Learning Points, Promotional Credits, Referral Rewards, Affiliate Commission, and Refund Balance.
5. Never promise guaranteed income or examination success. Non-cash learning points are **never** withdrawable money.

---

## 1. Core Scope
- **Student Gamification Dashboard:** Total points, level, badges, milestones, streak, weekly progress, monthly achievements, challenges, reward history, referral summary, next milestone (Android, desktop, responsive web; HI/EN/Hinglish).
- **Learning Points & Levels:** Configurable server-validated rules w/ daily/weekly caps, cooldowns, dedupe; paid subscriptions are never the sole path to higher levels.
- **Badges & Streaks:** Verified milestone badges; daily/weekly/monthly streaks (app login alone ≠ studying; timezone-safe boundaries; non-guilting recovery).
- **Challenges & Personalized Missions:** Daily/weekly/monthly challenges + AI/analytics-linked missions (no unhealthy study-hour pressure).
- **Referrals & Separate Affiliate Program:** Unique codes/links/QR; verified backend conversion trigger only; affiliate/ambassador role isolated from students; fixed/percentage/one-time/recurring commissions w/ hold period & refund clawback.
- **Wallet, Redemption & Payouts:** Immutable financial ledger for monetary balances; payout review, KYC/tax compliance, bank/approved methods, never claimed paid until confirmed.
- **Leaderboards & Social Sharing:** Weekly/monthly/exam/subject/challenge/community boards; no incompatible exam mixing; opt-out/hide public identity; clean branded share cards w/ zero private data.

## 2. Database & APIs (24 Net-New Entities #358–#381)
Reuses Part 21 `Referral`, `ReferralReward`, and conditional `WalletLedger`:
358. `learning_point_rules` · 359. `learning_point_transactions` · 360. `student_levels` · 361. `student_level_histories` · 362. `achievements` · 363. `student_achievements` · 364. `learning_streaks` · 365. `challenges` · 366. `challenge_participations` · 367. `challenge_progress` · 368. `personalized_missions` · 369. `referral_codes` · 370. `referral_attributions` · 371. `referral_conversions` · 372. `affiliate_profiles` · 373. `affiliate_campaigns` · 374. `affiliate_commissions` · 375. `reward_wallets` · 376. `reward_ledgers` · 377. `reward_redemptions` · 378. `payout_requests` · 379. `payout_transactions` · 380. `leaderboards` + `leaderboard_entries` + `reward_fraud_alerts` + `reward_audit_logs` (grouped: 27 logical models; **24 net-new table entries** numbered #358–#381, noted explicitly in `DATABASE_SCHEMA.md`).

*(Wait: let's keep exact canonical numbering clean in `DATABASE_SCHEMA.md` so every single table gets its own integer — #358–#382 = 25 net-new tables, reusing `Referral` #312 & `ReferralReward` #313 from Part 21.)*

## 3. Parts 1–26 Totals & Unresolved Decisions
- **Planned DB Entities:** **382 canonical-numbered** (before final consolidation pass across Parts 5–26).
- **Planned Test Cases:** **676+ total** (21 new Part 26 tests; **0 executed**).
- **Unresolved Decisions:** Final Indian tax/TDS/GST & KYC rules for affiliate payouts, minimum payout threshold & holding period, whether affiliate payouts ship in v1, exact point-rule caps/cooldowns, and leaderboard anonymity defaults for minors.
