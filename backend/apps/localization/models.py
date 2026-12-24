"""Localization & Accessibility models (Part 27 consolidated)."""
from __future__ import annotations

from django.conf import settings
from django.db import models

from apps.core.models import TimeStampedUUIDModel


class Language(TimeStampedUUIDModel):
    code = models.CharField(max_length=16, unique=True)  # e.g., hi, en, hinglish, ur
    name = models.CharField(max_length=64)
    native_name = models.CharField(max_length=64)
    is_rtl = models.BooleanField(default=False)
    is_active = models.BooleanField(default=False)
    support_tier = models.CharField(max_length=16, default="planned")  # p0, ready, planned

    def __str__(self) -> str:
        return f"{self.code} ({self.name})"


class TranslationKey(TimeStampedUUIDModel):
    key = models.CharField(max_length=192, unique=True)
    namespace = models.CharField(max_length=64, db_index=True, default="ui")
    description = models.TextField(blank=True)


class LocalizedContent(TimeStampedUUIDModel):
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("machine_translated", "Machine Translated"),
        ("human_review", "Human Review"),
        ("approved", "Approved"),
        ("published", "Published"),
    ]
    translation_key = models.ForeignKey(
        TranslationKey, null=True, blank=True, on_delete=models.CASCADE, related_name="translations"
    )
    language = models.ForeignKey(Language, on_delete=models.PROTECT, related_name="contents")
    entity_type = models.CharField(max_length=64, blank=True, db_index=True)
    entity_id = models.CharField(max_length=128, blank=True, db_index=True)
    field_name = models.CharField(max_length=64, default="text")
    text = models.TextField()
    status = models.CharField(max_length=24, choices=STATUS_CHOICES, default="draft", db_index=True)

    class Meta:
        indexes = [models.Index(fields=["entity_type", "entity_id", "language"])]


class AccessibilityPreference(TimeStampedUUIDModel):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="accessibility_preference"
    )
    font_scale = models.DecimalField(max_digits=3, decimal_places=2, default=1.00)
    high_contrast = models.BooleanField(default=False)
    reduced_motion = models.BooleanField(default=False)
    dyslexia_friendly_font = models.BooleanField(default=False)
    preferred_study_language = models.ForeignKey(
        Language, null=True, blank=True, on_delete=models.SET_NULL, related_name="study_users"
    )
