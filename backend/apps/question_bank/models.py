"""Question Bank models (Part 6 + Part D strict PYQ/Sample/Bank/AI/Unverified separation & duplicate tracking)."""
from __future__ import annotations

from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedUUIDModel
from apps.exams.models import Exam, ExamConfigVersion, Topic


class SourceType(models.TextChoices):
    VERIFIED_PYQ = "verified_pyq", "Verified Official PYQ"
    OFFICIAL_SAMPLE = "official_sample", "Official Sample Question"
    OFFICIAL_QUESTION_BANK = "official_question_bank", "Official Question Bank"
    TEACHER_VERIFIED = "teacher_verified", "Teacher Verified Important"
    AI_GENERATED = "ai_generated", "AI Generated Practice"
    UNVERIFIED_IMPORTED = "unverified_imported", "Unverified Imported Question"


class VerificationStatus(models.TextChoices):
    DRAFT = "draft", "Draft"
    AI_CHECKED = "ai_checked", "AI Checked"
    PENDING_REVIEW = "pending_review", "Pending Review"
    VERIFIED = "verified", "Verified"
    PUBLISHED = "published", "Published"
    OUTDATED = "outdated", "Outdated / Syllabus-Incompatible"
    REJECTED = "rejected", "Rejected"


class ContentLicense(TimeStampedUUIDModel):
    """Unified licensing model (consolidates Parts 6, 12, 15)."""
    name = models.CharField(max_length=128, unique=True)
    allow_offline_download = models.BooleanField(default=False)
    allow_redistribution = models.BooleanField(default=False)
    attribution_required = models.BooleanField(default=True)
    notes = models.TextField(blank=True)


class PYQSource(TimeStampedUUIDModel):
    exam = models.ForeignKey(Exam, on_delete=models.PROTECT, related_name="pyq_sources")
    year = models.PositiveSmallIntegerField()
    shift_label = models.CharField(max_length=64, blank=True)
    official_paper_ref = models.CharField(max_length=255, blank=True)
    official_url = models.URLField(max_length=512, blank=True)

    class Meta:
        unique_together = ("exam", "year", "shift_label")


class Question(TimeStampedUUIDModel):
    topic = models.ForeignKey(Topic, on_delete=models.PROTECT, related_name="questions")
    source_type = models.CharField(max_length=32, choices=SourceType.choices, db_index=True)
    verification_status = models.CharField(
        max_length=24, choices=VerificationStatus.choices, default=VerificationStatus.DRAFT, db_index=True
    )
    pyq_source = models.ForeignKey(PYQSource, null=True, blank=True, on_delete=models.PROTECT, related_name="questions")
    license = models.ForeignKey(ContentLicense, null=True, blank=True, on_delete=models.PROTECT)
    difficulty = models.CharField(
        max_length=16, choices=[("easy", "Easy"), ("medium", "Medium"), ("hard", "Hard")], default="medium"
    )
    prompt_text = models.TextField()
    prompt_text_hi = models.TextField(blank=True)
    options_json = models.JSONField(default=list)  # [{key: "A", text: "...", text_hi: "..."}]
    correct_option_key = models.CharField(max_length=8)
    explanation = models.TextField(blank=True)
    explanation_hi = models.TextField(blank=True)
    current_version = models.PositiveIntegerField(default=1)
    # Part D metadata, provenance, duplicate & outdated tracking (all backward-compatible)
    syllabus_version = models.ForeignKey(
        ExamConfigVersion, null=True, blank=True, on_delete=models.SET_NULL, related_name="questions"
    )
    exam_year = models.PositiveSmallIntegerField(null=True, blank=True)
    marks = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)
    question_type = models.CharField(max_length=24, default="mcq")
    source_url = models.URLField(max_length=512, blank=True, default="")
    last_verified_at = models.DateTimeField(null=True, blank=True)
    is_outdated = models.BooleanField(default=False, db_index=True)
    duplicate_group_id = models.CharField(max_length=64, blank=True, default="", db_index=True)
    has_conflicting_answer = models.BooleanField(default=False)

    def __str__(self) -> str:
        return f"[{self.source_type}] {self.prompt_text[:50]}"


class QuestionVersion(TimeStampedUUIDModel):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name="versions")
    version_number = models.PositiveIntegerField()
    snapshot = models.JSONField(default=dict)
    changed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)

    class Meta:
        unique_together = ("question", "version_number")


class QuestionCollection(TimeStampedUUIDModel):
    """Unified question collection (consolidates Parts 6, 7, 12)."""
    title = models.CharField(max_length=160)
    collection_type = models.CharField(max_length=32, default="practice")  # pyq, important, revision
    exam = models.ForeignKey(Exam, null=True, blank=True, on_delete=models.PROTECT, related_name="collections")
    questions = models.ManyToManyField(Question, related_name="collections", blank=True)
    is_published = models.BooleanField(default=False)
