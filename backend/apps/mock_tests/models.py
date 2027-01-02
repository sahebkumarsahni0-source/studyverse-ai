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



class MonthlyLiveTest(TimeStampedUUIDModel):
    """Monthly All-India / State Live Mega Prize Test with strict 1-day advance registration form gate."""
    title = models.CharField(max_length=180)
    month_label = models.CharField(max_length=32, default="2027-01")
    exam_scope = models.CharField(max_length=64, default="ALL")
    prize_rank_1_inr = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("50000.00"))
    prize_rank_2_inr = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("25000.00"))
    prize_rank_3_inr = models.DecimalField(max_digits=10, decimal_places=2, default=Decimal("10000.00"))
    duration_minutes = models.PositiveIntegerField(default=30)
    marks_per_correct = models.DecimalField(max_digits=6, decimal_places=2, default=Decimal("4.00"))
    negative_marks = models.DecimalField(max_digits=6, decimal_places=2, default=Decimal("1.00"))
    registration_opens_at = models.DateTimeField()
    registration_closes_at = models.DateTimeField()  # Must close 1 day before exam_starts_at
    exam_starts_at = models.DateTimeField()
    exam_ends_at = models.DateTimeField()
    questions_json = models.JSONField(default=list)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["-exam_starts_at"]


class MonthlyLiveRegistration(TimeStampedUUIDModel):
    """Mandatory 1-day advance registration form; ONLY registered students can see/click Join Live Test."""
    live_test = models.ForeignKey(MonthlyLiveTest, on_delete=models.CASCADE, related_name="registrations")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="monthly_live_registrations")
    full_name = models.CharField(max_length=150)
    phone = models.CharField(max_length=20)
    target_exam = models.CharField(max_length=120)
    state_district = models.CharField(max_length=120, blank=True, default="")
    admit_card_no = models.CharField(max_length=40, unique=True)

    class Meta:
        unique_together = ("live_test", "user")
        ordering = ["-created_at"]


class MonthlyLiveAttempt(TimeStampedUUIDModel):
    """Server-scored live attempt for a registered student in a MonthlyLiveTest."""
    STATUS_CHOICES = [("in_progress", "In Progress"), ("submitted", "Submitted")]
    live_test = models.ForeignKey(MonthlyLiveTest, on_delete=models.CASCADE, related_name="attempts")
    registration = models.OneToOneField(MonthlyLiveRegistration, on_delete=models.CASCADE, related_name="attempt")
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="monthly_live_attempts")
    started_at = models.DateTimeField()
    submitted_at = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="in_progress")
    answers_json = models.JSONField(default=dict)
    total_questions = models.PositiveIntegerField(default=0)
    correct_count = models.PositiveIntegerField(default=0)
    wrong_count = models.PositiveIntegerField(default=0)
    unanswered_count = models.PositiveIntegerField(default=0)
    score = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("0.00"))
    max_score = models.DecimalField(max_digits=8, decimal_places=2, default=Decimal("0.00"))
    percentage = models.DecimalField(max_digits=6, decimal_places=2, default=Decimal("0.00"))
    time_taken_seconds = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ("live_test", "user")
        ordering = ["-score", "time_taken_seconds", "submitted_at"]
