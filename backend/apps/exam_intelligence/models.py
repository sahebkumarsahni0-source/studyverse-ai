"""Part D Exam Intelligence models: evidence-backed TopicPriorityScore, syllabus notifications & audit logs."""
from __future__ import annotations

from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedUUIDModel
from apps.exams.models import Exam, ExamConfigVersion, Topic


class TopicPriorityScore(TimeStampedUUIDModel):
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name="priority_scores")
    topic = models.ForeignKey(Topic, on_delete=models.CASCADE, related_name="priority_scores")
    pyq_frequency_count = models.PositiveIntegerField(default=0)
    priority_tier = models.CharField(max_length=16, default="medium")  # high, medium, low
    score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    # Part D evidence-backed priority fields (never fabricate official_weightage!)
    official_weightage = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    weightage_is_official = models.BooleanField(default=False)
    syllabus_importance = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    evidence_json = models.JSONField(default=dict, blank=True)
    explanation = models.TextField(blank=True, default="")
    syllabus_version = models.ForeignKey(
        ExamConfigVersion, null=True, blank=True, on_delete=models.SET_NULL, related_name="priority_scores"
    )

    class Meta:
        unique_together = ("exam", "topic")


class SyllabusNotification(TimeStampedUUIDModel):
    """Alerts students when an official syllabus version changes (never deletes student progress)."""
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name="syllabus_notifications")
    syllabus_version = models.ForeignKey(ExamConfigVersion, on_delete=models.CASCADE, related_name="notifications")
    title = models.CharField(max_length=160)
    message = models.TextField()
    is_active = models.BooleanField(default=True)


class ExamIntelligenceAuditLog(TimeStampedUUIDModel):
    """Audit trail for all Admin actions across exams, syllabus, sources, duplicates & question verification."""
    actor = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="exam_intel_audit_logs"
    )
    action = models.CharField(max_length=64, db_index=True)
    target_type = models.CharField(max_length=48, blank=True, default="")
    target_id = models.CharField(max_length=64, blank=True, default="")
    details_json = models.JSONField(default=dict, blank=True)
