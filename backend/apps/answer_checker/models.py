"""Answer Checker & unified OCR models (Parts 9 & 14 consolidated)."""
from __future__ import annotations

from django.conf import settings
from django.db import models

from apps.core.models import StoredFile, TimeStampedUUIDModel


class HandwrittenSubmission(TimeStampedUUIDModel):
    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="handwritten_submissions")
    file = models.ForeignKey(StoredFile, on_delete=models.PROTECT, related_name="answer_submissions")
    prompt_text = models.TextField(blank=True)
    status = models.CharField(max_length=24, default="pending")


class OCRProcessingJob(TimeStampedUUIDModel):
    """Unified OCR job model (consolidates Part 9 & Part 14)."""
    submission = models.OneToOneField(
        HandwrittenSubmission, null=True, blank=True, on_delete=models.CASCADE, related_name="ocr_job"
    )
    status = models.CharField(max_length=24, default="queued")
    extracted_text = models.TextField(blank=True)
    is_simulated = models.BooleanField(default=True)


class RubricEvaluation(TimeStampedUUIDModel):
    submission = models.ForeignKey(HandwrittenSubmission, on_delete=models.CASCADE, related_name="evaluations")
    score_awarded = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    max_score = models.DecimalField(max_digits=6, decimal_places=2, default=10)
    feedback = models.TextField(blank=True)
    is_ai_estimate = models.BooleanField(default=True)
    disclaimer = models.CharField(
        max_length=255,
        default="AI-generated educational estimate only; not an official examiner mark.",
    )
    is_teacher_reviewed = models.BooleanField(default=False)
