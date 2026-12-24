"""Dynamic Examination Ecosystem models (Part 2 + Part D syllabus versioning & verification)."""
from __future__ import annotations

from django.db import models

from apps.core.models import TimeStampedUUIDModel


class BoardAuthority(TimeStampedUUIDModel):
    code = models.CharField(max_length=32, unique=True)  # e.g., BSEB, CBSE, BPSC, SSC, UPSC, NTA
    name = models.CharField(max_length=160)
    jurisdiction = models.CharField(max_length=64, default="India")
    official_website = models.URLField(max_length=255, blank=True)

    def __str__(self) -> str:
        return self.name


class ExamCategory(TimeStampedUUIDModel):
    """10 initial DB-driven Indian exam categories (extensible)."""
    slug = models.SlugField(max_length=64, unique=True)
    name = models.CharField(max_length=128)
    name_hi = models.CharField(max_length=128, blank=True)
    display_order = models.PositiveSmallIntegerField(default=0)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["display_order", "name"]

    def __str__(self) -> str:
        return self.name


class Exam(TimeStampedUUIDModel):
    category = models.ForeignKey(ExamCategory, on_delete=models.PROTECT, related_name="exams")
    authority = models.ForeignKey(BoardAuthority, on_delete=models.PROTECT, related_name="exams")
    slug = models.SlugField(max_length=96, unique=True)
    name = models.CharField(max_length=160)
    name_hi = models.CharField(max_length=160, blank=True)
    description = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    def __str__(self) -> str:
        return self.name


class ExamConfigVersion(TimeStampedUUIDModel):
    """Immutable 25-field examination configuration snapshot + Part D verification metadata."""
    VERIFICATION_CHOICES = [
        ("unverified", "Unverified"),
        ("pending_review", "Pending Review"),
        ("official_verified", "Official Verified"),
        ("deprecated", "Deprecated"),
    ]
    exam = models.ForeignKey(Exam, on_delete=models.PROTECT, related_name="versions")
    version_number = models.PositiveIntegerField()
    label = models.CharField(max_length=64)  # e.g., "2026 Official Pattern"
    is_current = models.BooleanField(default=False)
    is_locked = models.BooleanField(default=False)
    config_json = models.JSONField(default=dict)  # duration, marking, negative_marking, languages, stages, etc.
    official_source_url = models.URLField(max_length=512, blank=True)
    # Part D backward-compatible syllabus verification fields
    applicable_year = models.PositiveSmallIntegerField(null=True, blank=True)
    effective_date = models.DateField(null=True, blank=True)
    last_verified_at = models.DateTimeField(null=True, blank=True)
    verification_status = models.CharField(
        max_length=24, choices=VERIFICATION_CHOICES, default="unverified", db_index=True
    )
    syllabus_change_notes = models.TextField(blank=True, default="")

    class Meta:
        unique_together = ("exam", "version_number")

    def save(self, *args, **kwargs):
        if not self._state.adding:
            old = ExamConfigVersion.objects.filter(pk=self.pk).values_list("is_locked", flat=True).first()
            if old:
                raise ValueError("Locked ExamConfigVersion records are immutable.")
        super().save(*args, **kwargs)


class SyllabusChangeRecord(TimeStampedUUIDModel):
    """Tracks added, removed & modified topics between two syllabus versions without deleting history."""
    exam = models.ForeignKey(Exam, on_delete=models.CASCADE, related_name="syllabus_changes")
    from_version = models.ForeignKey(ExamConfigVersion, on_delete=models.PROTECT, related_name="diff_from")
    to_version = models.ForeignKey(ExamConfigVersion, on_delete=models.PROTECT, related_name="diff_to")
    added_topics_json = models.JSONField(default=list, blank=True)
    removed_topics_json = models.JSONField(default=list, blank=True)
    modified_topics_json = models.JSONField(default=list, blank=True)
    outdated_questions_flagged = models.PositiveIntegerField(default=0)
    summary = models.CharField(max_length=255, blank=True, default="")

    class Meta:
        unique_together = ("from_version", "to_version")


class ExamStage(TimeStampedUUIDModel):
    version = models.ForeignKey(ExamConfigVersion, on_delete=models.CASCADE, related_name="stages")
    name = models.CharField(max_length=96)  # e.g., Prelims, Mains, CBT-1
    order = models.PositiveSmallIntegerField(default=1)

    class Meta:
        ordering = ["order"]


class Subject(TimeStampedUUIDModel):
    stage = models.ForeignKey(ExamStage, on_delete=models.CASCADE, related_name="subjects")
    code = models.CharField(max_length=32, blank=True)
    name = models.CharField(max_length=128)
    name_hi = models.CharField(max_length=128, blank=True)
    order = models.PositiveSmallIntegerField(default=1)

    class Meta:
        ordering = ["order"]


class Chapter(TimeStampedUUIDModel):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name="chapters")
    name = models.CharField(max_length=160)
    name_hi = models.CharField(max_length=160, blank=True)
    order = models.PositiveSmallIntegerField(default=1)

    class Meta:
        ordering = ["order"]


class Topic(TimeStampedUUIDModel):
    chapter = models.ForeignKey(Chapter, on_delete=models.CASCADE, related_name="topics")
    name = models.CharField(max_length=160)
    name_hi = models.CharField(max_length=160, blank=True)
    order = models.PositiveSmallIntegerField(default=1)

    class Meta:
        ordering = ["order"]
