# STUDYVERSE AI — Reward Security & Fraud Prevention Policy

**Version:** 0.1 (Part 26 — Pre-Architecture Blueprint) · **Last Updated:** 2026-12-22

---

- Detects repeated device registrations, duplicate phones, duplicate payment instruments (where lawful), self-referrals, bots, temp accounts, referral bursts, refund abuse, and coordinated fakes.
- Uses risk scoring + **manual review** (`RewardFraudAlert`); **never** permanently bans users solely because two legitimate users share a device/network.
- Async idempotent calculations, concurrent-transaction safety, child/minor safeguards, audit logging (`RewardAuditLog`), and pre-launch Indian legal review for cash rewards/affiliate payouts.
