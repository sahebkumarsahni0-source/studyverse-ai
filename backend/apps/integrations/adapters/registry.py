"""Centralized Provider Adapter Registry with strict key-compatibility isolation."""
from __future__ import annotations

from typing import Callable, Type

from .ai_adapters import ClaudeAdapter, GeminiAdapter, GeminiEmbeddingAdapter, GenericOpenAICompatibleAdapter, OpenAIAdapter, OpenAIEmbeddingAdapter
from .base import BaseProviderAdapter, ProviderResponse
from .comms_auth_payment_storage_adapters import (
    FCMNotificationAdapter,
    FFmpegVideoAdapter,
    FirebaseAuthAdapter,
    GoogleOAuthAdapter,
    IndiaSMSOTPAdapter,
    RazorpayPaymentAdapter,
    S3StorageAdapter,
    SMTPEmailAdapter,
)
from .doc_speech_adapters import (
    AzureDocIntelligenceAdapter,
    GoogleVisionOCRAdapter,
    LocalOCRFallbackAdapter,
    SpeechToTextAdapter,
    TextToSpeechAdapter,
    TranslationAdapter,
)
from .search_adapters import BingSearchAdapter, GoogleProgrammableSearchAdapter

ADAPTER_CLASSES: list[Type[BaseProviderAdapter]] = [
    GeminiAdapter,
    OpenAIAdapter,
    ClaudeAdapter,
    GenericOpenAICompatibleAdapter,
    GeminiEmbeddingAdapter,
    OpenAIEmbeddingAdapter,
    GoogleProgrammableSearchAdapter,
    BingSearchAdapter,
    GoogleVisionOCRAdapter,
    AzureDocIntelligenceAdapter,
    LocalOCRFallbackAdapter,
    SpeechToTextAdapter,
    TextToSpeechAdapter,
    TranslationAdapter,
    IndiaSMSOTPAdapter,
    SMTPEmailAdapter,
    GoogleOAuthAdapter,
    FirebaseAuthAdapter,
    RazorpayPaymentAdapter,
    S3StorageAdapter,
    FFmpegVideoAdapter,
    FCMNotificationAdapter,
]

ADAPTER_REGISTRY: dict[str, Type[BaseProviderAdapter]] = {cls.provider_slug: cls for cls in ADAPTER_CLASSES}


def get_adapter_class(provider_slug: str, *, expected_category: str | None = None) -> Type[BaseProviderAdapter]:
    cls = ADAPTER_REGISTRY.get(provider_slug)
    if not cls:
        raise KeyError(f"No implemented adapter found for provider_slug='{provider_slug}'.")
    if expected_category and cls.category_slug != expected_category:
        raise ValueError(
            f"INCOMPATIBLE_PROVIDER: '{provider_slug}' belongs to '{cls.category_slug}', not '{expected_category}'."
        )
    return cls


def execute_with_compatible_fallback(
    adapters: list[BaseProviderAdapter],
    action: Callable[[BaseProviderAdapter], ProviderResponse],
) -> tuple[ProviderResponse, list[dict[str, str]]]:
    """Executes action across compatible same-category adapters; NEVER cross-falls back across categories."""
    if not adapters:
        return (
            ProviderResponse(
                ok=False,
                provider_slug="none",
                category_slug="none",
                error_code="NOT_CONFIGURED",
                error_message="No compatible adapters configured.",
            ),
            [],
        )
    target_category = adapters[0].category_slug
    chain: list[dict[str, str]] = []
    for idx, adapter in enumerate(adapters):
        if adapter.category_slug != target_category:
            chain.append({"provider": adapter.provider_slug, "status": "blocked_incompatible_category"})
            continue
        if idx > 0 and not adapter.allows_auto_fallback:
            chain.append({"provider": adapter.provider_slug, "status": "blocked_no_auto_fallback"})
            break
        resp = action(adapter)
        chain.append({"provider": adapter.provider_slug, "status": "ok" if resp.ok else resp.error_code})
        if resp.ok:
            return resp, chain
    return resp, chain
