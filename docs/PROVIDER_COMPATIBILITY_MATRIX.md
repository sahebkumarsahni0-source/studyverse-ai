# STUDYVERSE AI — Provider Compatibility Matrix

| Provider | Adapter | Admin Config | Connection Test | Automated Tests |
| --- | --- | --- | --- | --- |
| Gemini (`google-gemini`, `google-gemini-embed`) | IMPLEMENTED (`ai_adapters.py`) | READY (Addendum A) | READY (Live key required) | MOCK UNIT TESTS PASS |
| OpenAI (`openai`, `openai-embed`) | IMPLEMENTED (`ai_adapters.py`) | READY (Addendum A) | READY (Live key required) | MOCK UNIT TESTS PASS |
| Search (`google-cse`, `bing-search`) | IMPLEMENTED (`search_adapters.py`) | READY (Addendum A) | READY (Live key required) | MOCK UNIT TESTS PASS |
| OCR (`google-vision-ocr`, `azure-doc-intel`, `local-tesseract-ocr`) | IMPLEMENTED (`doc_speech_adapters.py`) | READY (Addendum A) | READY (Key / binary check) | MOCK UNIT TESTS PASS |
| SMS (`india-sms-otp`) | IMPLEMENTED (`comms_auth_payment_storage_adapters.py`) | READY (Addendum A) | READY (DLT key required) | UNIT TESTS PASS (CSPRNG/TTL/Rate-limit) |
| Email (`smtp-email`) | IMPLEMENTED (`comms_auth_payment_storage_adapters.py`) | READY (Addendum A) | READY (SMTP creds required) | UNIT TESTS PASS |
| OAuth (`google-oauth`, `firebase-auth`) | IMPLEMENTED (`comms_auth_payment_storage_adapters.py`) | READY (Addendum A) | READY (Client/SA required) | UNIT TESTS PASS (URL/JWT claims) |
| Payment (`razorpay`) | IMPLEMENTED (`comms_auth_payment_storage_adapters.py`) | READY (No auto-fallback) | READY (Key secret required) | UNIT TESTS PASS (Real HMAC-SHA256) |
| Storage (`s3-storage`) | IMPLEMENTED (`comms_auth_payment_storage_adapters.py`) | READY (Private ACL enforced) | READY (IAM keys required) | UNIT TESTS PASS |
| Speech (`stt-provider`, `tts-provider`) | IMPLEMENTED (`doc_speech_adapters.py`) | READY (Addendum A) | READY (Live key required) | UNIT TESTS PASS |
| Translation (`translation-provider`) | IMPLEMENTED (`doc_speech_adapters.py`) | READY (Addendum A) | READY (Live key required) | UNIT TESTS PASS |
| Notifications (`fcm-push`) | IMPLEMENTED (`comms_auth_payment_storage_adapters.py`) | READY (Addendum A) | READY (SA JSON required) | UNIT TESTS PASS |
| Video (`ffmpeg-video`) | IMPLEMENTED (`comms_auth_payment_storage_adapters.py`) | READY (Addendum A) | HONEST BINARY CHECK | UNIT TESTS PASS |

**Honest Status Note:** Live external API calls were **NOT** executed in the sandbox because zero live API keys are pre-installed. Every adapter honestly reports `MISSING_CREDENTIALS` or `BINARY_NOT_INSTALLED` when unconfigured, and is verified via deterministic mock HTTP transport and cryptographic unit tests.
