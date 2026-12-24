# STUDYVERSE AI — Multi-Provider Switching & Fallback Guide (Addendum A)

**Version:** 1.0-spec · **Last Updated:** 2026-12-22

---

## 1. Multi-Provider Adapter Architecture
Each category supports multiple configured providers (e.g., AI Provider A/B/C; SMS Provider A/B; Email Provider A/B) through one **stable internal adapter interface**.
- Modules request a *capability* (e.g., `ai_chat`, `ocr_extract`, `sms_otp`), never a specific vendor.
- Switching primary provider for supported adapters requires **zero source code edits**.
- Adding a brand-new incompatible vendor requires implementing and registering its backend adapter first.

## 2. Manual vs. Automatic Fallback
Admin configures per category & environment:
- Mode: `manual` or `automatic` fallback
- Provider priority ordering (primary / secondary / tertiary)
- Timeout, retry policy & max retry attempts

## 3. Safety Rule for Non-Idempotent Operations
- **Safe for automatic fallback:** read-only lookups, AI explanations (with idempotency key), embeddings, OCR retries, translation.
- **NO blind automatic fallback on non-idempotent financial/payment actions** (e.g., Razorpay charges, refunds, payouts) or live OTP SMS bursts without strict idempotency keys and duplicate-action guards.

## 4. Safe Rollback & Failure Recovery
Failed configuration updates or switching errors automatically keep the previous working configuration active. Every switch writes to `IntegrationConfigurationVersion` and `IntegrationAuditLog`.
