from __future__ import annotations

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from apps.core.models import TimeStampedUUIDModel


class StudentLearningProfile(TimeStampedUUIDModel):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="learning_profile")
    journey_stage = models.CharField(max_length=32, default="onboarding")
    personalization_enabled = models.BooleanField(default=True)
    daily_study_minutes = models.PositiveSmallIntegerField(default=60)
    # Part B Student Intelligence fields (all backward-compatible defaults)
    selected_state = models.CharField(max_length=32, blank=True, default="")
    selected_category = models.CharField(max_length=64, blank=True, default="")
    selected_exam = models.CharField(max_length=64, blank=True, default="")
    class_or_board = models.CharField(max_length=64, blank=True, default="")
    selected_subjects_json = models.JSONField(default=list, blank=True)
    exam_date = models.DateField(null=True, blank=True)
    estimated_learning_speed = models.CharField(max_length=24, default="calibrating")  # calibrating, steady, fast, careful
    learning_speed_score = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    actual_accuracy_pct = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    overall_progress_pct = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    strong_topics_json = models.JSONField(default=list, blank=True)
    weak_topics_json = models.JSONField(default=list, blank=True)
    last_learning_activity_at = models.DateTimeField(null=True, blank=True)


class Recommendation(TimeStampedUUIDModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="recommendations")
    target_type = models.CharField(max_length=32)
    target_id = models.CharField(max_length=64)
    reason_text = models.CharField(max_length=255)  # Mandatory human-readable reason!
    feedback_status = models.CharField(max_length=24, default="shown")
    priority = models.PositiveSmallIntegerField(default=3)
    metadata_json = models.JSONField(default=dict, blank=True)

    def save(self, *args, **kwargs):
        if not (self.reason_text or "").strip():
            raise ValidationError("Every recommendation must include a reason_text.")
        super().save(*args, **kwargs)


class IntelligenceConfig(TimeStampedUUIDModel):
    """Admin-configurable thresholds for Part B Student Intelligence."""
    key = models.CharField(max_length=32, unique=True, default="default")
    min_attempts_for_weakness = models.PositiveSmallIntegerField(default=3)
    weakness_accuracy_threshold = models.DecimalField(max_digits=5, decimal_places=2, default=50.00)
    strength_accuracy_threshold = models.DecimalField(max_digits=5, decimal_places=2, default=80.00)
    guessing_time_seconds = models.PositiveSmallIntegerField(default=5)
    default_diagnostic_questions = models.PositiveSmallIntegerField(default=6)


class DiagnosticAssessment(TimeStampedUUIDModel):
    STATUS_IN_PROGRESS = "in_progress"
    STATUS_COMPLETED = "completed"
    STATUS_ABANDONED = "abandoned"
    STATUS_CHOICES = (
        (STATUS_IN_PROGRESS, "In Progress"),
        (STATUS_COMPLETED, "Completed"),
        (STATUS_ABANDONED, "Abandoned"),
    )

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="diagnostic_assessments")
    exam_slug = models.CharField(max_length=64, blank=True, default="")
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default=STATUS_IN_PROGRESS, db_index=True)
    current_difficulty = models.CharField(max_length=16, default="medium")  # easy, medium, hard
    target_subjects_json = models.JSONField(default=list, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    report_json = models.JSONField(default=dict, blank=True)


class DiagnosticResponse(TimeStampedUUIDModel):
    ERROR_CHOICES = (
        ("", "None"),
        ("conceptual", "Conceptual Error"),
        ("memory", "Memory Error"),
        ("calculation", "Calculation Error"),
        ("misreading", "Misreading Question"),
        ("guessing", "Guessing Error"),
        ("time_management", "Time Management Issue"),
    )

    assessment = models.ForeignKey(DiagnosticAssessment, on_delete=models.CASCADE, related_name="responses")
    question_key = models.CharField(max_length=96)
    subject_name = models.CharField(max_length=96, db_index=True)
    chapter_name = models.CharField(max_length=128, blank=True, default="")
    difficulty = models.CharField(max_length=16, default="medium")
    is_correct = models.BooleanField(default=False)
    is_guessed = models.BooleanField(default=False)
    time_taken_seconds = models.PositiveIntegerField(default=0)
    error_category = models.CharField(max_length=24, choices=ERROR_CHOICES, blank=True, default="")

    class Meta:
        unique_together = ("assessment", "question_key")


class SubjectMastery(TimeStampedUUIDModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="subject_masteries")
    subject_name = models.CharField(max_length=96, db_index=True)
    attempts = models.PositiveIntegerField(default=0)
    correct = models.PositiveIntegerField(default=0)
    accuracy_pct = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    classification = models.CharField(max_length=24, default="insufficient_data")  # insufficient_data, weak, developing, strong

    class Meta:
        unique_together = ("user", "subject_name")


class ChapterMastery(TimeStampedUUIDModel):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="chapter_masteries")
    subject_name = models.CharField(max_length=96, db_index=True)
    chapter_name = models.CharField(max_length=128, db_index=True)
    attempts = models.PositiveIntegerField(default=0)
    correct = models.PositiveIntegerField(default=0)
    accuracy_pct = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    avg_time_seconds = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    classification = models.CharField(max_length=24, default="insufficient_data")

    class Meta:
        unique_together = ("user", "subject_name", "chapter_name")


class StudentProgressHistory(TimeStampedUUIDModel):
    """Append-only immutable progress log — old history is never overwritten."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="progress_history")
    event_type = models.CharField(max_length=48, db_index=True)
    summary = models.CharField(max_length=255)
    snapshot_json = models.JSONField(default=dict, blank=True)


class IntelligenceAuditLog(TimeStampedUUIDModel):
    """Audit log for every Admin rule change inside Part B."""
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="intelligence_audit_logs")
    action = models.CharField(max_length=64)
    details_json = models.JSONField(default=dict, blank=True)
