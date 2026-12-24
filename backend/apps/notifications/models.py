from __future__ import annotations
from django.conf import settings
from django.db import models
from apps.core.models import TimeStampedUUIDModel

class Notification(TimeStampedUUIDModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notifications")
    category = models.CharField(max_length=64, db_index=True)
    title = models.CharField(max_length=160)
    body = models.TextField()
    is_read = models.BooleanField(default=False)

class NotificationPreference(TimeStampedUUIDModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="notification_preference")
    push_enabled = models.BooleanField(default=True)
    email_enabled = models.BooleanField(default=True)
    sms_enabled = models.BooleanField(default=False)
    quiet_hours_start = models.TimeField(null=True, blank=True)
    quiet_hours_end = models.TimeField(null=True, blank=True)

class NotificationDeliveryLog(TimeStampedUUIDModel):
    """Distinguishes provider acceptance from confirmed delivery (Part 20)."""
    notification = models.ForeignKey(Notification, on_delete=models.CASCADE, related_name="delivery_logs")
    channel = models.CharField(max_length=24)  # in_app, fcm, web_push, email, sms
    status = models.CharField(max_length=32, default="queued")  # queued, provider_accepted, delivered, failed
    provider_message_id = models.CharField(max_length=128, blank=True)
