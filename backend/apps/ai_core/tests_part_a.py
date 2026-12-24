from datetime import timedelta
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from apps.ai_core.cache_quota import (
    check_and_consume_quota,
    get_cached_answer,
    invalidate_cache,
    store_cached_answer,
)
from apps.ai_core.models import AIAnswerCache, AIProviderQuota, AIUsageLog
from apps.ai_core.router import route_ai_request
from apps.ai_core.unified_engine import answer_question_unified
from apps.integrations.models import (
    IntegrationCategory,
    IntegrationConfiguration,
    IntegrationEnvironment,
    IntegrationProvider,
)

User = get_user_model()


class PartAZeroCostCacheAndQuotaTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.student = User.objects.create_user(email="student_a@test.local", password="Password@123", full_name="Student A")
        self.admin = User.objects.create_superuser(email="admin_a@test.local", password="Password@123", full_name="Admin A")

    @patch("apps.ai_core.unified_engine.generate_text_response")
    @patch("apps.ai_core.unified_engine.rag_answer")
    def test_cache_hit_skips_ai_api_call(self, mock_rag, mock_llm):
        mock_rag.return_value = {"grounded": False, "citations": []}
        mock_llm.return_value = {"text": "SI = PRT/100", "is_simulated": False, "model_name": "free-gemini"}

        first = answer_question_unified(self.student, "  Simple Interest   Formula  ", language="en", exam_scope="ssc")
        self.assertFalse(first["cache_hit"])
        self.assertEqual(mock_llm.call_count, 1)

        # Normalized query matches -> cache hit, ZERO AI call!
        second = answer_question_unified(self.student, "simple interest formula", language="en", exam_scope="ssc")
        self.assertTrue(second["cache_hit"])
        self.assertEqual(second["source_priority_used"], "answer_cache")
        self.assertEqual(mock_llm.call_count, 1)  # Still 1!
        self.assertEqual(second["hit_count"], 1)
        self.assertTrue(AIUsageLog.objects.filter(cache_hit=True, provider_status="CACHE_HIT").exists())

    def test_cache_scope_language_isolation_expiry_and_invalidation(self):
        store_cached_answer("ohm law", "V = IR (EN)", language="en", exam_scope="jee", ttl_seconds=3600)
        store_cached_answer("ohm law", "V = IR (HI)", language="hi", exam_scope="neet", ttl_seconds=3600)

        self.assertIsNotNone(get_cached_answer("ohm law", language="en", exam_scope="jee"))
        self.assertIsNone(get_cached_answer("ohm law", language="en", exam_scope="neet"))
        self.assertEqual(get_cached_answer("ohm law", language="hi", exam_scope="neet")["answer"], "V = IR (HI)")

        # Expired entry must NOT be returned
        entry = AIAnswerCache.objects.get(language="en", exam_scope="jee")
        entry.expires_at = timezone.now() - timedelta(seconds=10)
        entry.save()
        self.assertIsNone(get_cached_answer("ohm law", language="en", exam_scope="jee"))

        # Manual invalidation
        count = invalidate_cache(query="ohm law", language="hi", exam_scope="neet")
        self.assertEqual(count, 1)
        self.assertIsNone(get_cached_answer("ohm law", language="hi", exam_scope="neet"))

    def test_paid_provider_hard_blocked_when_allow_paid_fallback_false(self):
        AIProviderQuota.objects.create(
            provider_slug="paid-openai-test",
            is_enabled=True,
            is_paid_provider=True,
            allow_paid_auto_enable=False,
            daily_request_limit=100,
            minute_request_limit=10,
        )
        denied = check_and_consume_quota("paid-openai-test", allow_paid_fallback=False)
        self.assertFalse(denied["allowed"])
        self.assertEqual(denied["status"], "PAID_PROVIDER_BLOCKED")

        # Even if caller passes allow_paid_fallback=True, model-level lock blocks it
        denied2 = check_and_consume_quota("paid-openai-test", allow_paid_fallback=True)
        self.assertFalse(denied2["allowed"])
        self.assertEqual(denied2["status"], "PAID_PROVIDER_BLOCKED")

    @patch("apps.ai_core.unified_engine.generate_text_response")
    @patch("apps.ai_core.unified_engine.rag_answer")
    def test_quota_exhaustion_switches_to_db_only_fallback(self, mock_rag, mock_llm):
        mock_rag.return_value = {"grounded": False, "citations": []}
        AIProviderQuota.objects.create(
            provider_slug="free-gemini-test",
            is_enabled=True,
            is_paid_provider=False,
            daily_request_limit=1,
            minute_request_limit=1,
        )
        mock_llm.return_value = {"text": "Answer 1", "is_simulated": True, "model_name": "free-gemini-test"}

        r1 = answer_question_unified(
            self.student,
            "unique obscure topic alpha 111",
            provider_slug="free-gemini-test",
            use_cache=False,
        )
        self.assertEqual(r1["source_priority_used"], "llm_reasoning")
        self.assertEqual(mock_llm.call_count, 1)

        # Second call exceeds minute/daily quota -> DB-only fallback, NO LLM call!
        r2 = answer_question_unified(
            self.student,
            "unique obscure topic beta 222",
            provider_slug="free-gemini-test",
            use_cache=False,
        )
        self.assertEqual(r2["source_priority_used"], "db_only_fallback")
        self.assertTrue(r2["db_only_mode"])
        self.assertTrue(r2["is_simulated"])
        self.assertEqual(mock_llm.call_count, 1)

    def test_router_blocks_paid_provider_and_returns_db_only_fallback(self):
        cat, _ = IntegrationCategory.objects.get_or_create(
            slug="ai_llm",
            defaults={"name": "AI LLM", "allows_auto_fallback": True, "is_non_idempotent": False},
        )
        env, _ = IntegrationEnvironment.objects.get_or_create(name="test-env")
        prov, _ = IntegrationProvider.objects.get_or_create(
            slug="paid-router-lock-test",
            defaults={"name": "Paid Test Provider", "category": cat, "adapter_implemented": True},
        )
        IntegrationConfiguration.objects.create(
            provider=prov,
            environment=env,
            is_enabled=True,
            is_primary=True,
        )
        AIProviderQuota.objects.create(
            provider_slug="paid-router-lock-test",
            is_enabled=True,
            is_paid_provider=True,
            allow_paid_auto_enable=False,
        )
        out = route_ai_request("ai_teacher", "Hello", category_slug="ai_llm", allow_paid_fallback=False)
        self.assertEqual(out["provider_status"], "DB_ONLY_FALLBACK")
        self.assertTrue(out["db_only_mode"])
        self.assertEqual(out["fallback_chain"][0]["status"], "PAID_PROVIDER_BLOCKED")

    def test_admin_permissions_on_ai_core_monitoring_apis(self):
        # Unauthenticated -> 401/403
        res_unauth = self.client.get("/api/v1/ai-core/cache/stats/")
        self.assertIn(res_unauth.status_code, (401, 403))

        # Student -> 403 forbidden
        self.client.force_authenticate(user=self.student)
        self.assertEqual(self.client.get("/api/v1/ai-core/cache/stats/").status_code, 403)
        self.assertEqual(self.client.get("/api/v1/ai-core/quotas/").status_code, 403)

        # Admin -> 200 OK
        self.client.force_authenticate(user=self.admin)
        self.assertEqual(self.client.get("/api/v1/ai-core/cache/stats/").status_code, 200)
        q_post = self.client.post(
            "/api/v1/ai-core/quotas/",
            {"provider_slug": "google-gemini", "daily_request_limit": 50, "minute_request_limit": 5},
            format="json",
        )
        self.assertEqual(q_post.status_code, 200)
        self.assertFalse(q_post.json()["data"]["allow_paid_auto_enable"])
        self.assertEqual(self.client.get("/api/v1/ai-core/usage-summary/").status_code, 200)
