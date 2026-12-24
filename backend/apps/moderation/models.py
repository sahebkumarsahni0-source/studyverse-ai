from __future__ import annotations
from django.conf import settings
from django.db import models
from apps.core.models import TimeStampedUUIDModel

class ModerationReport(TimeStampedUUIDModel):
    reporter = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="filed_reports")
    category = models.CharField(max_length=64, db_index=True)
    target_type = models.CharField(max_length=32)
    target_id = models.CharField(max_length=64)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=24, default="open")

class ModerationAction(TimeStampedUUIDModel):
    report = models.ForeignKey(ModerationReport, on_delete=models.CASCADE, related_name="actions")
    decision = models.CharField(max_length=32)
    requires_human_review = models.BooleanField(default=True)  # Never auto-punish on uncertain AI alone!
    decided_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    notes = models.TextField(blank=True)

class ModerationAppeal(TimeStampedUUIDModel):
    action = models.ForeignKey(ModerationAction, on_delete=models.CASCADE, related_name="appeals")
    appellant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    reason = models.TextField()
    status = models.CharField(max_length=24, default="pending")
