"""Models for Automated Study Content Discovery, Extraction, Verification & Student Filtering."""
from __future__ import annotations

from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedUUIDModel
from apps.exams.models import BoardAuthority, Exam
from apps.question_bank.models import Question


class ContentStatus(models.TextChoices):
    DISCOVERED = "DISCOVERED", "Discovered"
    DOWNLOADED = "DOWNLOADED", "Downloaded"
    EXTRACTED = "EXTRACTED", "Extracted"
    AI_CHECKED = "AI_CHECKED", "AI Checked"
    SOURCE_VERIFIED = "SOURCE_VERIFIED", "Source Verified"
    PENDING_EXPERT_REVIEW = "PENDING_EXPERT_REVIEW", "Pending Expert Review"
    VERIFIED = "VERIFIED", "Verified"
    PUBLISHED = "PUBLISHED", "Published"
    REJECTED = "REJECTED", "Rejected"
    ARCHIVED = "ARCHIVED", "Archived"


class ContentSource(TimeStampedUUIDModel):
    authority = models.ForeignKey(BoardAuthority, null=True, blank=True, on_delete=models.SET_NULL, related_name="sources")
    name = models.CharField(max_length=160)
    base_url = models.URLField(max_length=512, unique=True)
    source_kind = models.CharField(
        max_length=32,
        choices=[
            ("official_board", "Official Board/Authority"),
            ("licensed_repo", "Licensed Repository"),
            ("official_news", "Official News/PIB"),
        ],
        default="official_board",
    )
    respect_robots_txt = models.BooleanField(default=True)
    license_status = models.CharField(max_length=64, default="review_required")  # public_official, licensed, review_required
    copyright_notes = models.TextField(blank=True)
    is_enabled = models.BooleanField(default=False)  # Safe default until reviewed/approved
    crawl_interval_hours = models.PositiveIntegerField(default=24)
    rate_limit_per_hour = models.PositiveIntegerField(default=30)
    health_status = models.CharField(max_length=32, default="not_checked")
    last_checked_at = models.DateTimeField(null=True, blank=True)
    last_error = models.TextField(blank=True)

    def __str__(self) -> str:
        return self.name


class DiscoveredDocument(TimeStampedUUIDModel):
    CONTENT_TYPES = [
        ("syllabus", "Syllabus"),
        ("pyq", "Previous Year Paper"),
        ("sample_paper", "Sample Paper"),
        ("answer_key", "Answer Key"),
        ("marking_scheme", "Marking Scheme"),
        ("current_affairs", "Current Affairs"),
    ]
    source = models.ForeignKey(ContentSource, on_delete=models.PROTECT, related_name="documents")
    exam = models.ForeignKey(Exam, null=True, blank=True, on_delete=models.SET_NULL, related_name="discovered_documents")
    url = models.URLField(max_length=1024, unique=True)
    title = models.CharField(max_length=255, blank=True)
    content_type = models.CharField(max_length=32, choices=CONTENT_TYPES, default="pyq")
    file_format = models.CharField(max_length=16, default="html")  # html, pdf, scan_pdf, doc
    year = models.PositiveSmallIntegerField(null=True, blank=True)
    shift_label = models.CharField(max_length=64, blank=True)
    language = models.CharField(max_length=16, default="hi")
    sha256_hash = models.CharField(max_length=64, blank=True, db_index=True)
    copyright_status = models.CharField(max_length=64, default="review_required")
    status = models.CharField(max_length=32, choices=ContentStatus.choices, default=ContentStatus.DISCOVERED, db_index=True)
    needs_reverification = models.BooleanField(default=False)
    error_message = models.TextField(blank=True)


class ExtractedQuestionCandidate(TimeStampedUUIDModel):
    SOURCE_TYPES = [
        ("original_pyq", "Original PYQ"),
        ("sample", "Sample / Official Model"),
        ("ai_generated", "AI Generated"),
    ]
    document = models.ForeignKey(DiscoveredDocument, on_delete=models.CASCADE, related_name="candidates")
    exam = models.ForeignKey(Exam, null=True, blank=True, on_delete=models.SET_NULL, related_name="question_candidates")
    fingerprint_hash = models.CharField(max_length=64, db_index=True)
    question_text = models.TextField()
    options_json = models.JSONField(default=list)
    answer_key = models.CharField(max_length=16, blank=True)
    explanation = models.TextField(blank=True)
    language = models.CharField(max_length=16, default="en")
    class_or_level = models.CharField(max_length=64, blank=True, db_index=True)
    subject_name = models.CharField(max_length=128, blank=True, db_index=True)
    chapter_name = models.CharField(max_length=160, blank=True)
    topic_name = models.CharField(max_length=160, blank=True)
    difficulty = models.CharField(max_length=16, default="medium")
    year = models.PositiveSmallIntegerField(null=True, blank=True)
    source_type = models.CharField(max_length=24, choices=SOURCE_TYPES, default="original_pyq")
    copyright_status = models.CharField(max_length=64, default="review_required")
    is_duplicate = models.BooleanField(default=False)
    duplicate_of = models.ForeignKey("self", null=True, blank=True, on_delete=models.SET_NULL)
    quality_flags = models.JSONField(default=list)
    status = models.CharField(max_length=32, choices=ContentStatus.choices, default=ContentStatus.EXTRACTED, db_index=True)
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    promoted_question = models.OneToOneField(Question, null=True, blank=True, on_delete=models.SET_NULL, related_name="ingestion_candidate")


class CurrentAffairsCandidate(TimeStampedUUIDModel):
    document = models.ForeignKey(DiscoveredDocument, on_delete=models.CASCADE, related_name="news_candidates")
    headline = models.CharField(max_length=255)
    summary = models.TextField()
    event_date = models.DateField(null=True, blank=True)
    publication_date = models.DateField(db_index=True)
    source_url = models.URLField(max_length=1024)
    language = models.CharField(max_length=16, default="hi")
    is_stale = models.BooleanField(default=False)
    status = models.CharField(max_length=32, choices=ContentStatus.choices, default=ContentStatus.EXTRACTED, db_index=True)


class ImportJobLog(TimeStampedUUIDModel):
    source = models.ForeignKey(ContentSource, on_delete=models.PROTECT, related_name="job_logs")
    status = models.CharField(max_length=24, default="running")  # running, completed, failed
    discovered_count = models.PositiveIntegerField(default=0)
    downloaded_count = models.PositiveIntegerField(default=0)
    extracted_count = models.PositiveIntegerField(default=0)
    duplicate_count = models.PositiveIntegerField(default=0)
    rejected_count = models.PositiveIntegerField(default=0)
    error_log = models.TextField(blank=True)


class StudentExamProfile(TimeStampedUUIDModel):
    """Multi-profile student targeting — backend strictly enforces active profile filtering."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="exam_profiles")
    exam = models.ForeignKey(Exam, on_delete=models.PROTECT, related_name="student_profiles")
    label = models.CharField(max_length=128)  # e.g., "Class 12 Science", "Bihar Police", "SSC CGL"
    class_or_level = models.CharField(max_length=64, blank=True)
    selected_subjects = models.JSONField(default=list)  # e.g., ["Physics", "Chemistry", "Maths"]
    is_active = models.BooleanField(default=False, db_index=True)

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.is_active:
            StudentExamProfile.objects.filter(user=self.user, is_active=True).exclude(pk=self.pk).update(is_active=False)
