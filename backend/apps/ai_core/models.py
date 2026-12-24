"""AI Core models (L1 — routes credentials via Addendum A integrations)."""
from __future__ import annotations

from django.db import models

from apps.core.models import TimeStampedUUIDModel
from apps.integrations.models import IntegrationConfiguration


class AIModelConfiguration(TimeStampedUUIDModel):
    integration = models.ForeignKey(
        IntegrationConfiguration, null=True, blank=True, on_delete=models.SET_NULL, related_name="ai_models"
    )
    model_name = models.CharField(max_length=128)
    capability = models.CharField(max_length=32, default="chat")  # chat, embedding, ocr, stt, tts
    is_mock_mode = models.BooleanField(default=True)
    max_output_tokens = models.PositiveIntegerField(default=1024)
    is_active = models.BooleanField(default=True)
    # Zero-Cost ₹0 hard locks (backward-compatible defaults)
    is_paid_tier = models.BooleanField(default=False)
    allow_paid_fallback = models.BooleanField(default=False)


class PromptTemplateVersion(TimeStampedUUIDModel):
    key = models.CharField(max_length=96, db_index=True)
    version = models.PositiveIntegerField(default=1)
    template_text = models.TextField()
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ("key", "version")


class AIUsageLog(TimeStampedUUIDModel):
    module_name = models.CharField(max_length=64, db_index=True)
    model_name = models.CharField(max_length=128)
    prompt_tokens = models.PositiveIntegerField(default=0)
    completion_tokens = models.PositiveIntegerField(default=0)
    is_simulated = models.BooleanField(default=True)
    estimated_cost_inr = models.DecimalField(max_digits=10, decimal_places=4, default=0)
    # Part A monitoring fields (backward-compatible defaults)
    cache_hit = models.BooleanField(default=False)
    provider_status = models.CharField(max_length=48, blank=True, default="")


class AICostBudget(TimeStampedUUIDModel):
    module_name = models.CharField(max_length=64, unique=True)
    daily_token_limit = models.PositiveIntegerField(default=100000)
    monthly_budget_inr = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    hard_stop_enabled = models.BooleanField(default=True)


class AIAnswerCache(TimeStampedUUIDModel):
    """Zero-Cost persistent answer cache keyed by normalized query hash + language + exam scope."""
    query_hash = models.CharField(max_length=64, db_index=True)
    normalized_query = models.TextField()
    language = models.CharField(max_length=16, default="hi", db_index=True)
    exam_scope = models.CharField(max_length=64, default="global", db_index=True)

    answer_text = models.TextField()
    source_priority_used = models.CharField(max_length=48, default="knowledge_library")
    verification_status = models.CharField(max_length=48, default="CACHED")
    citations_json = models.JSONField(default=list, blank=True)
    model_name = models.CharField(max_length=128, blank=True, default="")
    provider_slug = models.CharField(max_length=64, blank=True, default="")
    is_simulated = models.BooleanField(default=False)

    hit_count = models.PositiveIntegerField(default=0)
    last_hit_at = models.DateTimeField(null=True, blank=True)
    expires_at = models.DateTimeField(null=True, blank=True, db_index=True)
    is_active = models.BooleanField(default=True, db_index=True)

    class Meta:
        unique_together = ("query_hash", "language", "exam_scope")


class AIProviderQuota(TimeStampedUUIDModel):
    """Per-provider daily/minute free-tier quota & paid-provider hard lock."""
    provider_slug = models.CharField(max_length=64, unique=True, db_index=True)
    is_enabled = models.BooleanField(default=True)
    is_paid_provider = models.BooleanField(default=False)
    is_free_tier_only = models.BooleanField(default=True)
    allow_paid_auto_enable = models.BooleanField(default=False)
    daily_request_limit = models.PositiveIntegerField(default=100)
    minute_request_limit = models.PositiveIntegerField(default=10)


class AIProviderQuotaBucket(TimeStampedUUIDModel):
    """Atomic request counter bucket for concurrency-safe quota enforcement."""
    WINDOW_DAILY = "daily"
    WINDOW_MINUTE = "minute"
    WINDOW_CHOICES = ((WINDOW_DAILY, "Daily"), (WINDOW_MINUTE, "Minute"))

    provider_slug = models.CharField(max_length=64, db_index=True)
    window_type = models.CharField(max_length=16, choices=WINDOW_CHOICES)
    window_key = models.CharField(max_length=32, db_index=True)
    request_count = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ("provider_slug", "window_type", "window_key")
