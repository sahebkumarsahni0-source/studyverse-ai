# STUDYVERSE AI — Third-Party Provider Security Review Blueprint

**Version:** 0.1 (Part 22 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22

---

## Providers to Review Before Live Integration
Firebase (FCM/Auth), Razorpay (payments), AI/LLM & OCR/STT/TTS providers, SMS gateway (India/DLT), Email provider, Cloud object storage, Analytics, Video streaming & Live Classroom SDK, OAuth providers.

## Review Checklist
1. Backend-only credential management (`ProviderCredentialReference` — zero secrets in DB/frontend/APK).
2. Minimum required scopes/permissions.
3. Data-sharing, training opt-out, residency, and retention terms reviewed.
4. Kill-switch / disable procedure documented for compromised integrations.
