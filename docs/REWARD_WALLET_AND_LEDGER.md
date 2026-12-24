# STUDYVERSE AI — Reward Wallet & Immutable Ledger Specification

**Version:** 0.1 (Part 26 — Pre-Architecture Blueprint) · **Last Updated:** 2026-12-22

---

## 5 Strictly Separated Balance Types
1. **Learning Points** (non-cash, never withdrawable).
2. **Promotional Credits** (non-cash, campaign-scoped expiry).
3. **Referral Rewards** (configurable benefit/discount/credit).
4. **Affiliate Commission** (monetary, payout-eligible after hold & review).
5. **Refund Balance** (where legally/operationally applicable).

- Zero unauthorized transfers across balance types.
- Append-only atomic ledger (`RewardLedger`) for monetary balances (exact `Decimal`/paise precision).
- Redemption screen discloses value, conditions, required balance, expiry, restrictions, and final confirmation.
