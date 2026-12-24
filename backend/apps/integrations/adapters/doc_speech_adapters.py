"""OCR, Speech (STT/TTS), and Translation Provider Adapters (HI/EN/Hinglish)."""
from __future__ import annotations

import shutil

from .base import BaseProviderAdapter, ProviderResponse

ALLOWED_AUDIO_EXTS = (".wav", ".mp3", ".m4a", ".ogg", ".webm")
ALLOWED_TRANSLATION_LANGS = ("hi", "en", "hi-en", "hinglish")


class GoogleVisionOCRAdapter(BaseProviderAdapter):
    provider_slug = "google-vision-ocr"
    provider_name = "Google Cloud Vision OCR"
    category_slug = "ocr_document"
    required_secrets = ("api_key",)
    config_schema = {"base_url": "https://vision.googleapis.com/v1/images:annotate", "languages": ["hi", "en"]}

    def extract_text_from_base64(self, image_b64: str) -> ProviderResponse:
        url = f"{self.config.get('base_url') or self.config_schema['base_url']}?key={self.secrets.get('api_key', '')}"
        payload = {
            "requests": [
                {
                    "image": {"content": image_b64},
                    "features": [{"type": "DOCUMENT_TEXT_DETECTION"}],
                    "imageContext": {"languageHints": self.config.get("languages") or ["hi", "en"]},
                }
            ]
        }
        res = self._execute_with_retry("POST", url, {}, payload)
        if not res.ok:
            return res
        responses = res.data.get("responses") or []
        text = ((responses[0].get("fullTextAnnotation") or {}).get("text") or "") if responses else ""
        res.data = {"text": text, "languages": self.config.get("languages") or ["hi", "en"]}
        return res


class AzureDocIntelligenceAdapter(BaseProviderAdapter):
    provider_slug = "azure-doc-intel"
    provider_name = "Azure AI Document Intelligence"
    category_slug = "ocr_document"
    required_secrets = ("api_key",)
    config_schema = {"endpoint_url": "", "api_version": "2024-02-29-preview"}

    def parse_analyze_result(self, payload: dict) -> dict:
        analyze = payload.get("analyzeResult") or {}
        pages = [
            {"page_number": p.get("pageNumber"), "lines": [ln.get("content", "") for ln in (p.get("lines") or [])]}
            for p in (analyze.get("pages") or [])
        ]
        tables = [{"row_count": t.get("rowCount", 0), "column_count": t.get("columnCount", 0)} for t in (analyze.get("tables") or [])]
        return {"content": analyze.get("content", ""), "pages": pages, "tables": tables}


class LocalOCRFallbackAdapter(BaseProviderAdapter):
    provider_slug = "local-tesseract-ocr"
    provider_name = "Local Tesseract OCR Fallback"
    category_slug = "ocr_document"
    required_secrets = ()

    def test_connection(self) -> ProviderResponse:
        path = shutil.which("tesseract")
        if not path:
            return ProviderResponse(
                ok=False,
                provider_slug=self.provider_slug,
                category_slug=self.category_slug,
                error_code="BINARY_NOT_INSTALLED",
                error_message="Local `tesseract` binary is not installed on this host.",
            )
        return ProviderResponse(
            ok=True,
            provider_slug=self.provider_slug,
            category_slug=self.category_slug,
            data={"binary_path": path},
        )


class SpeechToTextAdapter(BaseProviderAdapter):
    provider_slug = "stt-provider"
    provider_name = "Speech-to-Text Adapter"
    category_slug = "speech_to_text"
    required_secrets = ("api_key",)
    config_schema = {"languages": ["hi-IN", "en-IN"]}

    def validate_audio_file(self, filename: str, size_bytes: int, max_bytes: int = 25 * 1024 * 1024) -> tuple[bool, str]:
        if not (filename or "").lower().endswith(ALLOWED_AUDIO_EXTS):
            return False, f"Unsupported audio format. Allowed: {', '.join(ALLOWED_AUDIO_EXTS)}"
        if size_bytes <= 0 or size_bytes > max_bytes:
            return False, "Audio file size is invalid or exceeds limit."
        return True, "ok"


class TextToSpeechAdapter(BaseProviderAdapter):
    provider_slug = "tts-provider"
    provider_name = "Text-to-Speech Adapter"
    category_slug = "text_to_speech"
    required_secrets = ("api_key",)
    config_schema = {"voices": ["hi-IN", "en-IN"], "max_chars": 4000}

    def validate_text(self, text: str, language: str = "hi") -> tuple[bool, str]:
        if not (text or "").strip():
            return False, "Text is required for TTS."
        if len(text) > int(self.config.get("max_chars") or 4000):
            return False, "Text exceeds max TTS character limit."
        if language not in ("hi", "en", "hi-IN", "en-IN"):
            return False, "Unsupported TTS language."
        return True, "ok"


class TranslationAdapter(BaseProviderAdapter):
    provider_slug = "translation-provider"
    provider_name = "Translation Adapter (HI/EN/Hinglish)"
    category_slug = "translation"
    required_secrets = ("api_key",)
    config_schema = {"supported_languages": list(ALLOWED_TRANSLATION_LANGS)}

    def validate_pair(self, source_lang: str, target_lang: str) -> tuple[bool, str]:
        if source_lang not in ALLOWED_TRANSLATION_LANGS or target_lang not in ALLOWED_TRANSLATION_LANGS:
            return False, f"Supported languages: {', '.join(ALLOWED_TRANSLATION_LANGS)}"
        return True, "ok"
