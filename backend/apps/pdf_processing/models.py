"""PDF Upload, Page-wise Extraction, OCR Tracking & Resume-Position Models."""
from __future__ import annotations

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from apps.core.models import StoredFile, TimeStampedUUIDModel
from apps.exams.models import Chapter, Exam, Subject, Topic
from apps.knowledge_base.models import KnowledgeItem


class PDFDocument(TimeStampedUUIDModel):
    STATUS_CHOICES = [
        ("uploaded", "Uploaded"),
        ("validated", "Validated"),
        ("processing", "Processing"),
        ("preview_ready", "Preview Ready"),
        ("partial_failure", "Partial Failure (Some Pages Failed)"),
        ("published", "Published"),
        ("rejected", "Rejected"),
    ]
    title = models.CharField(max_length=255)
    source_file = models.ForeignKey(StoredFile, on_delete=models.PROTECT, related_name="pdf_documents")
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    exam = models.ForeignKey(Exam, null=True, blank=True, on_delete=models.SET_NULL, related_name="pdf_documents")
    class_or_level = models.CharField(max_length=64, blank=True, db_index=True)
    subject = models.ForeignKey(Subject, null=True, blank=True, on_delete=models.SET_NULL)
    subject_name = models.CharField(max_length=128, blank=True)
    chapter = models.ForeignKey(Chapter, null=True, blank=True, on_delete=models.SET_NULL)
    chapter_name = models.CharField(max_length=160, blank=True)
    topic = models.ForeignKey(Topic, null=True, blank=True, on_delete=models.SET_NULL)
    topic_name = models.CharField(max_length=160, blank=True)
    language = models.CharField(max_length=16, default="hi")
    sha256_hash = models.CharField(max_length=64, db_index=True)
    total_pages = models.PositiveIntegerField(default=0)
    processed_pages = models.PositiveIntegerField(default=0)
    failed_pages = models.PositiveIntegerField(default=0)
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="uploaded", db_index=True)
    validation_error = models.TextField(blank=True)

    def clean(self) -> None:
        if self.source_file_id and not self.source_file.is_private:
            raise ValidationError("Uploaded PDF files must use private storage (is_private=True).")

    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)


class PDFPageResult(TimeStampedUUIDModel):
    """Explicit per-page processing record — ZERO silent page skipping."""
    PAGE_STATUS = [
        ("extracted", "Text Extracted"),
        ("ocr_needed", "Scanned / OCR Required"),
        ("empty", "Empty Page"),
        ("failed", "Failed"),
    ]
    document = models.ForeignKey(PDFDocument, on_delete=models.CASCADE, related_name="pages")
    page_number = models.PositiveIntegerField()
    status = models.CharField(max_length=20, choices=PAGE_STATUS, db_index=True)
    extracted_text = models.TextField(blank=True)
    ocr_provider_status = models.CharField(max_length=48, blank=True)  # e.g., NOT_CONFIGURED
    error_message = models.TextField(blank=True)

    class Meta:
        unique_together = ("document", "page_number")
        ordering = ["page_number"]


class PDFExtractedQuestion(TimeStampedUUIDModel):
    REVIEW_STATUS = [
        ("pending_preview", "Pending Preview"),
        ("edited", "Edited by Admin"),
        ("approved", "Approved"),
        ("published", "Published to Knowledge DB"),
        ("rejected", "Rejected"),
    ]
    document = models.ForeignKey(PDFDocument, on_delete=models.CASCADE, related_name="extracted_questions")
    page_number = models.PositiveIntegerField()
    question_index = models.PositiveIntegerField(default=1)
    fingerprint_hash = models.CharField(max_length=64, db_index=True)
    question_text = models.TextField()
    options_json = models.JSONField(default=list, blank=True)
    answer_key = models.CharField(max_length=32, blank=True)
    explanation = models.TextField(blank=True)
    is_duplicate = models.BooleanField(default=False)
    quality_flags = models.JSONField(default=list, blank=True)
    review_status = models.CharField(max_length=24, choices=REVIEW_STATUS, default="pending_preview", db_index=True)
    published_item = models.OneToOneField(
        KnowledgeItem, null=True, blank=True, on_delete=models.SET_NULL, related_name="source_pdf_question"
    )

    class Meta:
        ordering = ["page_number", "question_index"]


class PDFStudyProgress(TimeStampedUUIDModel):
    """Stores student's exact resume position in an uploaded PDF for AI Teacher."""
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="pdf_progress")
    document = models.ForeignKey(PDFDocument, on_delete=models.CASCADE, related_name="student_progress")
    last_page_number = models.PositiveIntegerField(default=1)
    last_question_index = models.PositiveIntegerField(default=0)
    completed_count = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ("user", "document")



class StudyPDFResource(TimeStampedUUIDModel):
    """Strictly organized Class-wise & Exam-wise Study PDF Library (Official Public Portals + Admin Added)."""
    title = models.CharField(max_length=220)
    exam_slug = models.CharField(max_length=64, db_index=True, default="all-boards")
    exam_name = models.CharField(max_length=120, default="NCERT / State & Central Boards")
    class_or_level = models.CharField(max_length=64, db_index=True, default="Class 10")
    subject_name = models.CharField(max_length=100, db_index=True, default="All Subjects")
    pdf_url = models.URLField(max_length=600)
    source_authority = models.CharField(max_length=120, default="Official Public Portal")
    language = models.CharField(max_length=16, default="hi-en")
    is_official_public = models.BooleanField(default=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["class_or_level", "exam_slug", "subject_name", "title"]
