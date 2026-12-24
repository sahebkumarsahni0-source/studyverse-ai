# STUDYVERSE AI — Notification Database Design

**Version:** 0.1 (Part 20 — Pre-Architecture Blueprint)  
**Last Updated:** 2026-12-22  
**Note:** Consolidates prior per-module notification tables (`StudyNotificationPreference`, `NewsNotificationPreference`, `CommunityNotification`, and Part 18 `Notification*`) into one canonical model group.

---

## 11 Planned Entities (Canonical #289–#299)
289. `notifications` (`Notification`) — recipient, category, priority, title/body snapshot, deep_link, read_at, deleted_at, source ref.
290. `notification_templates` (`NotificationTemplate`) — key, language (`hi`/`en`/`hinglish`), title, body, category, priority, allowed_vars, fallback_lang, status.
291. `notification_preferences` (`NotificationPreference`) — user, category toggles, email/push/sms flags, timezone, quiet_start/end, preferred_days, security_lock flag.
292. `notification_devices` (`NotificationDevice`) — user, platform (`android`/`web`), encrypted/hashed token ref, active, last_seen, invalidated_at.
293. `notification_providers` (`NotificationProvider`) — channel, provider_name, enabled, rate_limit, config_ref (no plaintext secrets), health_status.
294. `notification_deliveries` (`NotificationDelivery`) — notification, channel, provider, status (`created`/`queued`/`processing`/`sent_to_provider`/`delivered`/`failed`/`retrying`/`expired`/`cancelled`), provider_msg_id, idempotency_key.
295. `notification_schedules` (`NotificationSchedule`) — recurring/scheduled UTC trigger, RRULE/cron, user timezone, active, next_run_at, expires_at.
296. `notification_events` (`NotificationEvent`) — source module event trigger payload (redacted) & dedupe hash.
297. `notification_retries` (`NotificationRetry`) — delivery FK, attempt_no, scheduled_retry_at, backoff_secs, error_summary.
298. `notification_campaigns` (`NotificationCampaign`) — admin announcement, audience filter, approval state, scheduled_at, cancelled_at.
299. `notification_audit_logs` (`NotificationAuditLog`) — immutable admin/provider/template/campaign audit entries (links w/ `AdminAuditLog`).
