"""Mock Test & CBT models (exact Decimal scoring, server-authoritative timer, frozen snapshots + Part E test modes)."""
from __future__ import annotations

from decimal import Decimal
from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedUUIDModel
from apps.exams.models import Exam
from apps.question_bank.models import Question


class MockTestTemplate(TimeStampedUUIDModel):
    TEST_MODE_CHOICES = [
        ("daily_mini", "Daily Mini Test"),
        ("chapter", "Chapter Test"),
        ("subject", "Subject Test"),
        ("weekly", "Weekly Test"),
        ("full_mock", "Full Mock Test"),
        ("pyq_practice", "Previous Year Paper Practice"),
        ("weak_topic", "Weak Topic Test"),
    ]
    exam = models.ForeignKey(Exam, on_delete=models.PROTECT, related_name="mock_templates")
    title = models.CharField(max_length=160)
    test_mode = models.CharField(max_length=24, choices=TEST_MODE_CHOICES, default="full_mock")
    duration_minutes = models.PositiveIntegerField(default=60)
    marks_per_correct = models.DecimalField(max_digits=6, decimal_places=2, default=Decimal("1.00"))
    negative_marks = models.DecimalField(max_digits=6, decimal_places=2, default=Decimal("0.25"))
    is_published = models.BooleanField(default=False)


class MockTestVersion(TimeStampedUUIDModel):
    template = models.ForeignKey(MockTestTemplate, on_delete=models.PROTECT, related_name="versions")
    version_number = models.PositiveIntegerField(default=1)
    frozen_questions_json = models.JSONField(default=list)  # Frozen snapshot so history never shifts!
    marks_per_correct = models.DecimalField(max_digits=6, decimal_places=2)
    negative_marks = models.DecimalField(max_digits=6, decimal_places=2)
    duration_minutes = models.PositiveIntegerField()

    class Meta:
        unique_together = ("template", "version_number")


class MockTestQuestion(TimeStampedUUIDModel):
    template = models.ForeignKey(MockTestTemplate, on_delete=models.CASCADE, related_name="items")
    question = models.ForeignKey(Question, on_delete=models.PROTECT)
    order = models.PositiveSmallIntegerField(default=1)

    class Meta:
        ordering = ["order"]
        unique_together = ("template", "question")


class TestAttempt(TimeStampedUUIDModel):
    STATUS_CHOICES = [("in_progress", "In Progress"), ("submitted", "Submitted"), ("expired", "Expired")]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="test_attempts")
    version = models.ForeignKey(MockTestVersion, on_delete=models.PROTECT, related_name="attempts")
    started_at = models.DateTimeField()
    expires_at = models.DateTimeField()
    submitted_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="in_progress")


class AttemptResponse(TimeStampedUUIDModel):
    attempt = models.ForeignKey(TestAttempt, on_delete=models.CASCADE, related_name="responses")
    question_id_str = models.CharField(max_length=64)
    selected_option_key = models.CharField(max_length=8, blank=True)

    class Meta:
        unique_together = ("attempt", "question_id_str")


class TestResult(TimeStampedUUIDModel):
    attempt = models.OneToOneField(TestAttempt, on_delete=models.PROTECT, related_name="result")
    total_questions = models.PositiveIntegerField()
    correct_count = models.PositiveIntegerField()
    wrong_count = models.PositiveIntegerField()
    unanswered_count = models.PositiveIntegerField()
    raw_score = models.DecimalField(max_digits=8, decimal_places=2)
    max_score = models.DecimalField(max_digits=8, decimal_places=2)
    percentage = models.DecimalField(max_digits=6, decimal_places=2)
