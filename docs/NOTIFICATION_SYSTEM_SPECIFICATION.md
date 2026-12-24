# STUDYVERSE AI — Centralized Notification, Communication, Reminder & Alert Management Specification

**Version:** 0.1 (Part 20 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22  
**Phase:** Phase 0 — Specification Collection (No Application Code Written)  
**Status:** Design draft only — no external notification providers configured or claimed live.  
**Preserved Requirements:** Parts 1–19 fully preserved.

---

## Critical Rules
1. Zero coding yet; wait for **Part 21** before architecture sign-off/implementation.
2. One centralized notification service used by all 21 platform modules (no fragmented per-module senders).
3. Support Android (FCM), Web Push (where supported), Email, SMS (DLT-compliant where applicable), In-App Center, Reminders, and Critical Alerts.
4. Full Hindi, English, and Hinglish template support with safe variable escaping.
5. Never claim SMS/Email/Push delivery works until a real provider is configured and tested; distinguish **provider acceptance** from **confirmed delivery**.

---

## 1. Categories (21 Core)
Study reminders, Revision reminders, Study plan updates, Mock test reminders, Mock test results, Assignment deadlines, Assignment results, AI Answer Checker results, New PYQs, Important Questions, Current Affairs, New video lectures, Live class reminders, Teacher announcements, Doubt replies, Community replies, Subscription updates, Payment receipts, Security alerts, Account updates, System maintenance alerts.

## 2. Channels & UX
- **In-App Center:** List, unread count, read/unread toggle, category, timestamp, safe preview (zero deleted/inaccessible content), click-to-open deep link, mark read / mark all read, delete, category filter, pagination/lazy load.
- **Android Push (FCM):** Device registration, multi-device tokens, refresh, logout invalidation, click handling & deep link, failure tracking; **zero sensitive data in push payloads**.
- **Web/Desktop Push:** Explain benefit **before** requesting permission (never auto-prompt on first load); handle denied/unsupported browsers, service worker, expiry, unsubscribe.
- **Email:** Account verification, password reset, security alerts, payment confirmation, expiry, teacher announcements, key updates; retry/failure tracking; zero raw tokens/passwords in body.
- **SMS:** OTP, critical security/transactional alerts; Indian mobile number validation + DLT compliance where applicable; zero promo SMS without consent.

## 3. Preferences, Quiet Hours & Timezones
- Per-category opt-in/out; **essential security & legally required alerts separated** from optional notifications (cannot be accidentally disabled).
- User-configured timezone, quiet-hour start/end, preferred study reminder time, preferred days, DST handling. Optional notifications suppressed during quiet hours.

## 4. Smart Scheduling, Priorities & Deep Links
- Integrates Study Planner (actual timetable + timezone), Mock Tests (idempotent alerts), Live Classes/Videos (enrolled/authorized users only), Parent Dashboard (strict Part 17 privacy — zero private AI chats/notes/confidential data), Teacher & Admin operational alerts (RBAC-scoped).
- **Priorities:** `Critical`, `High`, `Normal`, `Low` (batch/group repetitive low-priority items; never mark promos as `Critical`).
- **Scheduling Engine (Celery + Redis):** Immediate, scheduled, recurring, event-based, delayed, cancel, reschedule, expire; stored in UTC, displayed in user local timezone.
- **Deep Links:** Re-verify authentication & permissions upon open; never expose protected resources via raw URLs.

## 5. Delivery Tracking, Retries & Multilingual Templates
- States: `Created`, `Queued`, `Processing`, `Sent to provider`, `Delivered` (only where provider confirms), `Failed`, `Retrying`, `Expired`, `Cancelled`.
- Exponential backoff, max retries, DLQ/failed queue, invalid token cleanup, timeout handling, idempotency keys (zero duplicate payment/security alerts).
- Reusable `NotificationTemplate` in Hindi/English/Hinglish (title, body, category, priority, deep link, safe vars, language fallback; HTML/template-injection protected).

## 6. Analytics, Admin Control & Cost Control
- Aggregated metrics: created, provider accepted, confirmed delivered, failed, open/click rate (where measurable), category perf, retry count, latency.
- Admin dashboard (`/api/v1/admin/notifications/`): announcements (approval workflow for large-scale blasts), templates, providers, delivery monitoring, retry policies, schedule/cancel, audit logs.
- Cost/scale: Celery workers, Redis queues, batching, provider rate limits, deduplication, template caching, auto-cleanup.

## 7. Cross-Module Integration (21 Modules)
Auth, Student Profiles, AI Teacher, Question Bank, Important Q Intelligence, Mock Tests, AI Answer Checker, Study Planner, Revision System, Performance Analytics, Current Affairs, Notes/Formula Book, Video Learning, Live Classes, Community, Doubt Solving, Parent Dashboard, Teacher Portal, Admin Control Center, Search & Discovery, Subscriptions & Payments.

---

## Parts 1–20 Review & Consolidation Check
- **Unified Notification Schema:** Part 20 consolidates earlier scattered notification models (`StudyNotificationPreference` from Part 10, `NewsNotificationPreference` from Part 13, `CommunityNotification` from Part 16, and `NotificationTemplate`/`Campaign`/`Delivery` from Part 18) into one canonical **11-entity** system (`NOTIFICATION_DATABASE_DESIGN.md`).
- **Planned DB Totals:** **299** canonical-numbered planned entities (11 Part 20 entities listed #289–#299; **after** final consolidation pass across Parts 5–20, distinct table count will be tighter).
- **Planned Test Totals:** **542+ planned test cases** (25 planned tests in Part 20; **0 executed**).
- **Unresolved Decisions:** Final SMS (+ DLT), Email, and Web Push VAPID providers; exact quiet-hour default window; max retry/backoff timings; bulk announcement approval threshold; retention window for old read notifications & delivery logs.

---

## Part 24 Cross-Reference — Support Notifications
- Uses centralized Part 20 service for ticket created, reply, status change, info request, escalation, resolution, reopen, and feedback events (redacted push payloads; respects user preferences).

---

## Part 25 Cross-Reference — Moderation Notifications
- Uses centralized Part 20 service for content-under-review, removal, warning, restriction, appeal received/decision, and restoration notices without exposing confidential reporter identities.

---

## Part 26 Cross-Reference — Reward Notifications
- Uses centralized Part 20 service for points earned, badge, level up, challenge start/complete, streak milestone, referral success, reward available, commission approved, and payout status (respecting quiet hours & anti-spam limits).

---

## Part 27 Cross-Reference — Multilingual Notification Fallback
- Integrates `UserLanguagePreference` with Part 20 safe fallback templates across Push, Email, SMS, reminders, security alerts, and teacher announcements.
