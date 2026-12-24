"""Comprehensive unit tests for all 20 STUDYVERSE AI third-party provider adapters (mock HTTP transport)."""
import hashlib
import hmac
import time

from django.core.management import call_command
from django.test import TestCase

from apps.integrations.adapters import ADAPTER_REGISTRY, execute_with_compatible_fallback, get_adapter_class
from apps.integrations.adapters.ai_adapters import ClaudeAdapter, GeminiAdapter, GeminiEmbeddingAdapter, GenericOpenAICompatibleAdapter, OpenAIAdapter, OpenAIEmbeddingAdapter
from apps.integrations.adapters.comms_auth_payment_storage_adapters import (
    FCMNotificationAdapter,
    FFmpegVideoAdapter,
    FirebaseAuthAdapter,
    GoogleOAuthAdapter,
    IndiaSMSOTPAdapter,
    RazorpayPaymentAdapter,
    S3StorageAdapter,
    SMTPEmailAdapter,
)
from apps.integrations.adapters.doc_speech_adapters import (
    AzureDocIntelligenceAdapter,
    GoogleVisionOCRAdapter,
    LocalOCRFallbackAdapter,
    SpeechToTextAdapter,
    TextToSpeechAdapter,
    TranslationAdapter,
)
from apps.integrations.adapters.search_adapters import BingSearchAdapter, GoogleProgrammableSearchAdapter, is_safe_public_url
from apps.integrations.models import IntegrationProvider


class ProviderAdapterMatrixTests(TestCase):
    def test_seed_registers_all_20_adapters(self):
        call_command("seed_registered_providers")
        self.assertEqual(IntegrationProvider.objects.filter(adapter_implemented=True).count(), 22)
        self.assertEqual(len(ADAPTER_REGISTRY), 22)

    def test_gemini_and_openai_llm_adapters_text_and_json(self):
        def mock_gemini(_m, _u, _h, _p, _t):
            return 200, {
                "candidates": [{"content": {"parts": [{"text": '{"answer":"B"}'}]}}],
                "usageMetadata": {"promptTokenCount": 12, "candidatesTokenCount": 5},
            }

        gem = GeminiAdapter(secrets={"api_key": "fake-gem"}, transport=mock_gemini)
        res = gem.generate_text("Return JSON", json_output=True)
        self.assertTrue(res.ok)
        self.assertEqual(res.data["json"], {"answer": "B"})
        self.assertEqual(res.usage["prompt_tokens"], 12)

        def mock_openai(_m, _u, _h, _p, _t):
            return 200, {
                "choices": [{"message": {"content": '{"answer":"C"}'}}],
                "usage": {"prompt_tokens": 10, "completion_tokens": 4},
            }

        oa = OpenAIAdapter(secrets={"api_key": "fake-oa"}, transport=mock_openai)
        res_oa = oa.generate_text("Return JSON", json_output=True)
        self.assertTrue(res_oa.ok)
        self.assertEqual(res_oa.data["json"], {"answer": "C"})

        # Missing credentials must fail honestly
        missing = GeminiAdapter(secrets={}).generate_text("hi")
        self.assertFalse(missing.ok)
        self.assertEqual(missing.error_code, "MISSING_CREDENTIALS")

    def test_embedding_adapters_dimension_validation(self):
        def mock_gem_emb(_m, _u, _h, _p, _t):
            return 200, {"embeddings": [{"values": [0.1, 0.2, 0.3]}]}

        emb = GeminiEmbeddingAdapter(secrets={"api_key": "k"}, config={"expected_dim": 3}, transport=mock_gem_emb)
        self.assertTrue(emb.embed_texts(["hello"]).ok)
        bad_dim = emb.embed_texts(["hello"], expected_dim=768)
        self.assertFalse(bad_dim.ok)
        self.assertEqual(bad_dim.error_code, "DIMENSION_MISMATCH")

        def mock_oa_emb(_m, _u, _h, _p, _t):
            return 200, {"data": [{"embedding": [0.5, 0.5]}]}

        oa_emb = OpenAIEmbeddingAdapter(secrets={"api_key": "k"}, config={"expected_dim": 2}, transport=mock_oa_emb)
        self.assertTrue(oa_emb.embed_texts(["hello"]).ok)

    def test_search_adapters_and_url_safety(self):
        self.assertFalse(is_safe_public_url("http://127.0.0.1/admin"))
        self.assertFalse(is_safe_public_url("http://169.254.169.254/latest/meta-data"))
        self.assertTrue(is_safe_public_url("https://ncert.nic.in/textbook.php"))

        def mock_cse(_m, _u, _h, _p, _t):
            return 200, {"items": [{"title": "NCERT", "link": "https://ncert.nic.in/a", "snippet": "ok"}, {"title": "Bad", "link": "http://localhost/x", "snippet": "no"}]}

        cse = GoogleProgrammableSearchAdapter(secrets={"api_key": "k"}, config={"search_engine_id": "cx1"}, transport=mock_cse)
        r = cse.search("photosynthesis")
        self.assertTrue(r.ok)
        self.assertEqual(len(r.data["results"]), 1)
        self.assertFalse(r.data["results"][0]["auto_verified"])

        def mock_bing(_m, _u, _h, _p, _t):
            return 200, {"webPages": {"value": [{"name": "CBSE", "url": "https://cbse.gov.in", "snippet": "ok"}]}}

        bing = BingSearchAdapter(secrets={"api_key": "k"}, transport=mock_bing)
        self.assertTrue(bing.search("class 10").ok)

    def test_ocr_speech_and_translation_adapters(self):
        def mock_vision(_m, _u, _h, _p, _t):
            return 200, {"responses": [{"fullTextAnnotation": {"text": "प्रश्न 1: बल का मात्रक"}}]}

        vis = GoogleVisionOCRAdapter(secrets={"api_key": "k"}, transport=mock_vision)
        self.assertIn("बल", vis.extract_text_from_base64("abc").data["text"])

        az = AzureDocIntelligenceAdapter(secrets={"api_key": "k"})
        parsed = az.parse_analyze_result({"analyzeResult": {"content": "hello", "pages": [{"pageNumber": 1, "lines": [{"content": "Q1"}]}], "tables": [{"rowCount": 2, "columnCount": 3}]}})
        self.assertEqual(len(parsed["pages"]), 1)
        self.assertEqual(parsed["tables"][0]["row_count"], 2)

        # Local binary checks execute honestly without faking success
        loc = LocalOCRFallbackAdapter().test_connection()
        self.assertIn(loc.error_code, ("", "BINARY_NOT_INSTALLED"))
        ff = FFmpegVideoAdapter().test_connection()
        self.assertIn(ff.error_code, ("", "BINARY_NOT_INSTALLED"))

        self.assertTrue(SpeechToTextAdapter(secrets={"api_key": "k"}).validate_audio_file("q.wav", 1024)[0])
        self.assertFalse(SpeechToTextAdapter(secrets={"api_key": "k"}).validate_audio_file("bad.exe", 1024)[0])
        self.assertTrue(TextToSpeechAdapter(secrets={"api_key": "k"}).validate_text("नमस्ते", "hi")[0])
        self.assertTrue(TranslationAdapter(secrets={"api_key": "k"}).validate_pair("hi", "hinglish")[0])

    def test_sms_otp_email_oauth_razorpay_s3_and_fcm(self):
        code, digest = IndiaSMSOTPAdapter.generate_otp()
        self.assertEqual(len(code), 6)
        now = time.time()
        self.assertTrue(IndiaSMSOTPAdapter.verify_otp(code, digest, issued_at_ts=now)[0])
        self.assertFalse(IndiaSMSOTPAdapter.verify_otp("000000", digest, issued_at_ts=now, attempts_used=3)[0])
        self.assertFalse(IndiaSMSOTPAdapter.verify_otp(code, digest, issued_at_ts=now - 400)[0])

        self.assertTrue(SMTPEmailAdapter(secrets={"smtp_password": "p"}, config={"host": "smtp.example.com", "from_email": "noreply@example.com"}).validate_config()[0])
        self.assertIn("accounts.google.com", GoogleOAuthAdapter(secrets={"client_secret": "s"}, config={"client_id": "cid", "redirect_uri": "https://app/cb"}).build_authorization_url("st"))

        fb = FirebaseAuthAdapter(secrets={"service_account_json": "{}"}, config={"project_id": "sv-proj"})
        self.assertTrue(fb.validate_token_claims({"aud": "sv-proj", "iss": "https://securetoken.google.com/sv-proj", "exp": int(time.time()) + 300})[0])
        self.assertFalse(fb.validate_token_claims({"aud": "wrong", "iss": "bad", "exp": 0})[0])

        # Real Razorpay HMAC-SHA256 verification
        rz = RazorpayPaymentAdapter(secrets={"key_secret": "sec_test", "webhook_secret": "wh_test"})
        sig = hmac.new(b"sec_test", b"order_1|pay_1", hashlib.sha256).hexdigest()
        self.assertTrue(rz.verify_payment_signature("order_1", "pay_1", sig))
        self.assertFalse(rz.verify_payment_signature("order_1", "pay_1", "tampered"))
        wh_body = b'{"event":"payment.captured"}'
        wh_sig = hmac.new(b"wh_test", wh_body, hashlib.sha256).hexdigest()
        self.assertTrue(rz.verify_webhook_signature(wh_body, wh_sig))
        self.assertFalse(rz.verify_webhook_signature(wh_body, "bad_sig"))

        # S3 private ACL guard
        s3 = S3StorageAdapter(secrets={"access_key_id": "a", "secret_access_key": "b"})
        self.assertTrue(s3.validate_object_key("private/ncert/a.pdf", acl="private")[0])
        self.assertFalse(s3.validate_object_key("private/a.pdf", acl="public-read")[0])

        fcm = FCMNotificationAdapter(secrets={"service_account_json": "{}"}, config={"project_id": "sv"})
        self.assertEqual(fcm.build_message_payload("tok123", "Test", "Body")["message"]["token"], "tok123")

    def test_incompatible_provider_key_and_fallback_blocked(self):
        with self.assertRaises(ValueError):
            get_adapter_class("openai", expected_category="payment_gateway")

        def fail_auth(_m, _u, _h, _p, _t):
            return 401, {}

        def ok_oa(_m, _u, _h, _p, _t):
            return 200, {"choices": [{"message": {"content": "fallback ok"}}]}

        gem = GeminiAdapter(secrets={"api_key": "bad"}, transport=fail_auth)
        oa = OpenAIAdapter(secrets={"api_key": "good"}, transport=ok_oa)
        resp, chain = execute_with_compatible_fallback([gem, oa], lambda a: a.generate_text("hello"))
        self.assertTrue(resp.ok)
        self.assertEqual(resp.provider_slug, "openai")
        self.assertEqual(len(chain), 2)

    def test_claude_and_custom_openai_compatible_adapters(self):
        def mock_claude(_m, _u, _h, _p, _t):
            return 200, {"content": [{"text": '{"answer":"A"}'}], "usage": {"input_tokens": 8, "output_tokens": 3}}

        cl = ClaudeAdapter(secrets={"api_key": "cl-key"}, transport=mock_claude)
        res = cl.generate_text("Return JSON", json_output=True)
        self.assertTrue(res.ok)
        self.assertEqual(res.data["json"], {"answer": "A"})

        def mock_custom(_m, _u, _h, _p, _t):
            return 200, {"choices": [{"message": {"content": "custom ok"}}], "usage": {"prompt_tokens": 4, "completion_tokens": 2}}

        cust = GenericOpenAICompatibleAdapter(
            secrets={"api_key": "cust-key"},
            config={"base_url": "https://api.groq.com/openai/v1", "model_name": "llama-3.1-8b"},
            transport=mock_custom,
        )
        res_c = cust.generate_text("hello")
        self.assertTrue(res_c.ok)
        self.assertEqual(res_c.data["text"], "custom ok")
