from datetime import datetime, time
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase

from apps.ai_core.builtin_knowledge import BUILTIN_PACK_VERSION, get_builtin_pack_meta, lookup_builtin_knowledge
from apps.ai_core.unified_engine import answer_question_unified
from apps.notifications.models import Notification, NotificationDeliveryLog, NotificationPreference
from apps.notifications.services import dispatch_learning_reminder

User = get_user_model()


class UnifiedKnowledgeAndNotificationTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(email="student_kb@test.local", password="Password@123", full_name="Test Student")

    def test_builtin_pack_meta_and_bilingual_lookup(self):
        meta = get_builtin_pack_meta()
        self.assertEqual(meta["version"], BUILTIN_PACK_VERSION)
        self.assertGreaterEqual(meta["entry_count"], 8)
        hi = lookup_builtin_knowledge("simple interest formula", language="hi")
        en = lookup_builtin_knowledge("simple interest formula", language="en")
        self.assertIsNotNone(hi)
        self.assertIsNotNone(en)
        self.assertIn("साधारण ब्याज", hi["answer"])
        self.assertIn("SI =", en["answer"])

    @patch("apps.ai_core.unified_engine.rag_answer")
    def test_priority_1_knowledge_library_wins_over_builtin_and_llm(self, mock_rag):
        mock_rag.return_value = {
            "grounded": True,
            "answer": "Verified from Admin Knowledge Library",
            "verification_status": "OFFICIAL_VERIFIED",
            "citations": [{"title": "Polity Note", "source_name": "Admin KB", "source_url": ""}],
            "is_simulated": False,
            "llm_provider": "kb-rag",
        }
        out = answer_question_unified(self.user, "simple interest formula", language="en")
        self.assertEqual(out["source_priority_used"], "knowledge_library")
        self.assertTrue(out["grounded"])
        self.assertEqual(out["verification_status"], "OFFICIAL_VERIFIED")

    @patch("apps.ai_core.unified_engine.rag_answer")
    @patch("apps.ai_core.unified_engine.resolve_search_provider")
    def test_priority_3_builtin_used_when_kb_empty_and_search_unconfigured(self, mock_search, mock_rag):
        mock_rag.return_value = {"grounded": False, "citations": []}
        mock_search.return_value = {"configured": False, "status": "NOT_CONFIGURED"}
        out = answer_question_unified(self.user, "Newton second law force formula", language="en")
        self.assertEqual(out["source_priority_used"], "builtin_knowledge_pack")
        self.assertEqual(out["live_search_status"], "NOT_CONFIGURED")
        self.assertIn("F = m", out["answer"])

    @patch("apps.ai_core.unified_engine.rag_answer")
    @patch("apps.ai_core.unified_engine.generate_text_response")
    def test_priority_4_llm_provider_offline_graceful_fallback(self, mock_llm, mock_rag):
        mock_rag.return_value = {"grounded": False, "citations": []}
        mock_llm.side_effect = RuntimeError("Provider down")
        out = answer_question_unified(self.user, "Completely obscure quantum question xyz999", language="hi")
        self.assertTrue(out["ok"])
        self.assertEqual(out["source_priority_used"], "llm_reasoning")
        self.assertFalse(out["grounded"])
        self.assertTrue(out["is_simulated"])
        self.assertEqual(out["model_name"], "provider-offline-fallback")

    @patch("apps.ai_core.unified_engine.rag_answer")
    def test_empty_prompt_rejected_cleanly(self, mock_rag):
        out = answer_question_unified(self.user, "   ")
        self.assertFalse(out["ok"])
        self.assertEqual(out["error_code"], "EMPTY_PROMPT")
        mock_rag.assert_not_called()

    def test_notification_scheduler_respects_preferences_and_quiet_hours(self):
        pref = NotificationPreference.objects.create(
            user=self.user,
            push_enabled=True,
            quiet_hours_start=time(22, 0),
            quiet_hours_end=time(6, 0),
        )
        # During quiet hours -> skipped
        skipped = dispatch_learning_reminder(self.user, "daily_study", channel="fcm", now=datetime(2026, 12, 23, 23, 30))
        self.assertFalse(skipped["sent"])
        self.assertEqual(skipped["reason"], "QUIET_HOURS")

        # Outside quiet hours -> queued & logged
        sent = dispatch_learning_reminder(self.user, "mock_test", channel="fcm", now=datetime(2026, 12, 23, 10, 0))
        self.assertTrue(sent["sent"])
        self.assertEqual(Notification.objects.filter(user=self.user).count(), 1)
        self.assertEqual(NotificationDeliveryLog.objects.filter(channel="fcm").count(), 1)

        # User disables push -> skipped
        pref.push_enabled = False
        pref.save()
        blocked = dispatch_learning_reminder(self.user, "revision", channel="fcm", now=datetime(2026, 12, 23, 11, 0))
        self.assertFalse(blocked["sent"])
        self.assertEqual(blocked["reason"], "PUSH_DISABLED_BY_USER")
