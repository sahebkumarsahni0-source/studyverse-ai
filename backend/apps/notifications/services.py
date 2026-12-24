"""Automatic Learning Notification Scheduler respecting student preferences & quiet hours."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from .models import Notification, NotificationDeliveryLog, NotificationPreference

REMINDER_TEMPLATES: dict[str, dict[str, str]] = {
    "daily_study": {
        "title": "Daily Study Reminder",
        "body": "Aaj ka study goal complete karne ka samay ho gaya hai. Chalo shuru karein!",
    },
    "todays_class": {
        "title": "Today's Class Reminder",
        "body": "Aapki aaj ki scheduled class ready hai.",
    },
    "incomplete_class": {
        "title": "Incomplete Class Reminder",
        "body": "Aapki pichhli class adhoori hai — jahan chhoda tha wahin se continue karein.",
    },
    "chapter_completion": {
        "title": "Chapter Completion Reminder",
        "body": "Ek aur step! Apna current chapter aaj complete karein.",
    },
    "mock_test": {
        "title": "Mock Test Reminder",
        "body": "Exam readiness badhane ke liye ek CBT Mock Test attempt karein.",
    },
    "revision": {
        "title": "Revision Reminder",
        "body": "Weak topics ka quick revision aapki accuracy tezi se badhayega.",
    },
    "inactivity_comeback": {
        "title": "We Miss You — Welcome Back!",
        "body": "Kuch din se aapki padhai pause hai. Chalo aaj ek 10-minute session se wapas shuru karein!",
    },
}


def _in_quiet_hours(pref: NotificationPreference, now_time) -> bool:
    if not pref.quiet_hours_start or not pref.quiet_hours_end:
        return False
    start, end = pref.quiet_hours_start, pref.quiet_hours_end
    if start <= end:
        return start <= now_time <= end
    return now_time >= start or now_time <= end


def dispatch_learning_reminder(
    user,
    reminder_type: str,
    *,
    channel: str = "fcm",
    now: datetime | None = None,
) -> dict[str, Any]:
    """Creates notification & delivery log ONLY if student's preferences permit it."""
    if reminder_type not in REMINDER_TEMPLATES:
        raise ValueError(f"Unknown reminder_type: {reminder_type}")

    pref, _ = NotificationPreference.objects.get_or_create(user=user)
    current_time = (now or datetime.now()).time()

    if _in_quiet_hours(pref, current_time):
        return {"sent": False, "reason": "QUIET_HOURS", "channel": channel}

    if channel in ("fcm", "web_push") and not pref.push_enabled:
        return {"sent": False, "reason": "PUSH_DISABLED_BY_USER", "channel": channel}
    if channel == "email" and not pref.email_enabled:
        return {"sent": False, "reason": "EMAIL_DISABLED_BY_USER", "channel": channel}
    if channel == "sms" and not pref.sms_enabled:
        return {"sent": False, "reason": "SMS_DISABLED_BY_USER", "channel": channel}

    tpl = REMINDER_TEMPLATES[reminder_type]
    notif = Notification.objects.create(
        user=user,
        category=reminder_type,
        title=tpl["title"],
        body=tpl["body"],
    )
    log = NotificationDeliveryLog.objects.create(
        notification=notif,
        channel=channel,
        status="queued",
    )
    return {
        "sent": True,
        "notification_id": str(notif.id),
        "delivery_log_id": str(log.id),
        "channel": channel,
        "status": log.status,
    }
