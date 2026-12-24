"""Seeds all 16 Addendum A Centralized API & Integration Manager categories (ZERO fake API keys)."""
from django.core.management.base import BaseCommand

from apps.integrations.models import IntegrationCategory, IntegrationEnvironment

CATEGORIES = [
    ("ai_llm", "AI Models (LLM)", True, False, "Gemini, OpenAI and other supported LLM providers."),
    ("ai_embedding", "Embedding Models", True, False, "Semantic embedding providers for pgvector RAG."),
    ("internet_search", "Internet Search APIs", True, False, "Provider-independent live search adapters."),
    ("ocr_document", "OCR & Document Processing", True, False, "Scanned PDF & handwritten answer OCR."),
    ("speech_to_text", "Speech-to-Text (STT)", True, False, "Voice question & audio transcription."),
    ("text_to_speech", "Text-to-Speech (TTS)", True, False, "Hindi/English audio tutor narration."),
    ("translation", "Translation APIs", True, False, "Multilingual translation providers."),
    ("sms_otp", "SMS & OTP Providers", False, True, "DLT-compliant SMS/OTP (no blind auto-fallback)."),
    ("email", "Email Providers", True, False, "Transactional email delivery."),
    ("google_oauth", "Google Login & OAuth", False, False, "OAuth2 / OIDC authentication providers."),
    ("firebase_push", "Firebase & Push Notifications", True, False, "FCM push notification delivery."),
    ("payment_gateway", "Payment Gateways", False, True, "Razorpay etc. Non-idempotent: NO auto-fallback."),
    ("cloud_storage", "Cloud Storage", False, False, "Private object storage for PDFs & media."),
    ("video_streaming", "Video Processing & Streaming", True, False, "Transcoding, DRM & adaptive streaming."),
    ("analytics_monitoring", "Analytics & Monitoring", True, False, "APM, crash & usage telemetry."),
    ("other_external", "Other External Integrations", False, False, "Future configurable integrations."),
]

ENVIRONMENTS = [
    ("development", False),
    ("testing", False),
    ("staging", True),
    ("production", True),
]


class Command(BaseCommand):
    help = "Seed all 16 centralized API categories and 4 environments (zero fake credentials)."

    def handle(self, *args, **options):
        cat_created = 0
        for slug, name, allow_fb, non_idem, desc in CATEGORIES:
            _, created = IntegrationCategory.objects.update_or_create(
                slug=slug,
                defaults={
                    "name": name,
                    "allows_auto_fallback": allow_fb,
                    "is_non_idempotent": non_idem,
                    "description": desc,
                },
            )
            if created:
                cat_created += 1

        env_created = 0
        for name, req_mfa in ENVIRONMENTS:
            _, created = IntegrationEnvironment.objects.update_or_create(
                name=name,
                defaults={"requires_mfa_for_secrets": req_mfa},
            )
            if created:
                env_created += 1

        self.stdout.write(
            self.style.SUCCESS(
                f"Seeded {cat_created} new categories ({len(CATEGORIES)} total) and "
                f"{env_created} new environments ({len(ENVIRONMENTS)} total). ZERO fake API keys inserted."
            )
        )
