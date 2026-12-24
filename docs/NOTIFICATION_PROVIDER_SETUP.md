# STUDYVERSE AI — Notification Provider Setup Guide (Pre-Config Blueprint)

**Version:** 0.1 (Part 20 — No Providers Configured or Tested Yet)  
**Last Updated:** 2026-12-22

---

## Provider Adapter Plan
- **Android Push:** Firebase Cloud Messaging (FCM) — service-account credentials stored backend-only via env/secret manager.
- **Web Push:** Standards-based Web Push (VAPID keys stored backend-only) + Service Worker registration.
- **Email:** Configurable SMTP / transactional email provider adapter (SPF/DKIM/DMARC required before live launch).
- **SMS (India):** Configurable SMS gateway adapter with **Indian mobile number validation** and **DLT template/entity ID compliance** where applicable; promotional SMS blocked unless legally consented.

## Honesty & Activation Gate
No provider may be labelled `Active`, `Connected`, or `Delivered` in admin or user UI until real credentials are configured and an end-to-end delivery test succeeds.
