"""Unified Analytics models (consolidates Parts 7, 11, 17 ParentReport & Part 28 Mastery)."""
from __future__ import annotations

from django.conf import settings
from django.db import models
from apps.core.models import TimeStampedUUIDModel
from apps.exams.models import Exam, Topic


class TopicMasterySnapshot(TimeStampedUUIDModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="mastery_snapshots")
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE)
    attempts_count = models.PositiveIntegerField(default=0)
    accuracy_pct = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)  # Honest null when no data
    classification = models.CharField(max_length=24, default="insufficient_data")


class PerformanceReport(TimeStampedUUIDModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="performance_reports")
    exam = models.ForeignKey(Exam, null=True, blank=True, on_delete=models.SET_NULL)
    report_type = models.CharField(max_length=32, default="student")  # student, parent
    summary_json = models.JSONField(default=dict)
    is_estimate = models.BooleanField(default=False)
