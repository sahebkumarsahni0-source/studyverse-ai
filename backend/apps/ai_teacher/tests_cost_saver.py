"""Tests for 3-in-1 AI Cost-Saver Engine & Admin Bulk JSON/CSV MCQ Importer."""
from __future__ import annotations

from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from apps.ai_teacher.models import CachedAIAnswer
from apps.personalization.services import get_or_create_profile
from apps.question_bank.models import Question

User = get_user_model()


class StudyVerseCostSaverTests(TestCase):
    def setUp(self):
        self.student_a = User.objects.create_user(email="st_a@studyverse.in", password="Pass1234!", full_name="Student A")
        self.student_b = User.objects.create_user(email="st_b@studyverse.in", password="Pass1234!", full_name="Student B")
        self.student_upsc = User.objects.create_user(email="st_u@studyverse.in", password="Pass1234!", full_name="UPSC Student")
        self.admin = User.objects.create_superuser(email="admin_cs@studyverse.in", password="Pass1234!", full_name="Admin")

        for u in (self.student_a, self.student_b):
            p = get_or_create_profile(u)
            p.selected_state = "BR"
            p.selected_exam = "bseb"
            p.class_or_board = "Class 10"
            p.save()

        pu = get_or_create_profile(self.student_upsc)
        pu.selected_state = "ALL"
        pu.selected_exam = "upsc-cse"
        pu.class_or_board = "Graduate"
        pu.save()

    @patch("apps.ai_teacher.views.answer_question_unified")
    def test_chitchat_prefilter_zero_api_calls(self, mock_llm):
        c = APIClient()
        c.force_authenticate(user=self.student_a)
        res = c.post("/api/v1/ai-teacher/ask/", {"prompt": "Hi!", "language": "hi"}, format="json")
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.data["data"]["served_from_cache"])
        self.assertEqual(res.data["data"]["cost_saver_mode"], "prefilter")
        mock_llm.assert_not_called()

        res2 = c.post("/api/v1/ai-teacher/ask/", {"prompt": "Ek joke sunao", "language": "hi"}, format="json")
        self.assertEqual(res2.status_code, 200)
        self.assertEqual(res2.data["data"]["cost_saver_mode"], "prefilter")
        mock_llm.assert_not_called()

    @patch("apps.ai_teacher.views.answer_question_unified")
    def test_smart_db_answer_cache_and_strict_scope_isolation(self, mock_llm):
        mock_llm.return_value = {
            "answer": "Ohm's Law kehta hai ki V = I * R (constant temperature par voltage current ke proportional hota hai).",
            "is_simulated": False,
            "model_name": "gemini-flash-lite",
            "citations": [],
        }
        ca = APIClient()
        ca.force_authenticate(user=self.student_a)
        r1 = ca.post("/api/v1/ai-teacher/ask/", {"prompt": "Ohm's Law kya hai?", "language": "hi"}, format="json")
        self.assertEqual(r1.status_code, 200)
        self.assertFalse(r1.data["data"]["served_from_cache"])
        self.assertEqual(mock_llm.call_count, 1)

        # Student B (same Bihar Board Class 10 scope) asks same question -> ₹0 DB Cache hit!
        cb = APIClient()
        cb.force_authenticate(user=self.student_b)
        r2 = cb.post("/api/v1/ai-teacher/ask/", {"prompt": "ohms law kya hai", "language": "hi"}, format="json")
        self.assertEqual(r2.status_code, 200)
        self.assertTrue(r2.data["data"]["served_from_cache"])
        self.assertEqual(r2.data["data"]["cost_saver_mode"], "db_cache")
        self.assertEqual(mock_llm.call_count, 1)  # Still 1! Zero extra API call!

        # UPSC student asks same question -> MUST NOT get Class 10 cached answer (strict scope isolation)
        cu = APIClient()
        cu.force_authenticate(user=self.student_upsc)
        r3 = cu.post("/api/v1/ai-teacher/ask/", {"prompt": "Ohm's Law kya hai?", "language": "hi"}, format="json")
        self.assertEqual(r3.status_code, 200)
        self.assertFalse(r3.data["data"]["served_from_cache"])
        self.assertEqual(mock_llm.call_count, 2)

        # Admin cost-savings endpoint reports cache hits
        cadm = APIClient()
        cadm.force_authenticate(user=self.admin)
        rs = cadm.get("/api/v1/ai-core/admin/cost-savings/")
        self.assertEqual(rs.status_code, 200)
        self.assertGreaterEqual(rs.data["data"]["total_cache_hits"], 1)

    def test_admin_bulk_csv_mcq_importer_and_deduplication(self):
        # Student forbidden
        cs = APIClient()
        cs.force_authenticate(user=self.student_a)
        rf = cs.post("/api/v1/mock-tests/admin/bulk-import-mcqs/", {"csv_text": "prompt,option_a,option_b,correct\nQ1,A,B,A"}, format="json")
        self.assertEqual(rf.status_code, 403)

        # Admin imports CSV and auto-publishes CBT Mock Test
        ca = APIClient()
        ca.force_authenticate(user=self.admin)
        csv_payload = (
            "prompt,option_a,option_b,option_c,option_d,correct,explanation,difficulty\n"
            "SI unit of electric current is?,Volt,Ampere,Ohm,Watt,B,Current is measured in Ampere.,easy\n"
            "Capital of Bihar is?,Gaya,Patna,Motihari,Bhagalpur,B,Patna is the capital of Bihar.,easy\n"
            "Capital of Bihar is?,Gaya,Patna,Motihari,Bhagalpur,B,Duplicate row should be skipped.,easy"
        )
        res = ca.post(
            "/api/v1/mock-tests/admin/bulk-import-mcqs/",
            {
                "exam_slug": "bihar-police-constable",
                "exam_name": "Bihar Police Constable",
                "subject_name": "General Science & GK",
                "topic_name": "Bihar Police Practice Set 1",
                "csv_text": csv_payload,
                "publish_mock_title": "Bihar Police Free CBT Mock #1",
                "mark_verified": True,
            },
            format="json",
        )
        self.assertEqual(res.status_code, 201)
        data = res.data["data"]
        self.assertEqual(data["imported_count"], 2)
        self.assertEqual(data["skipped_duplicates"], 1)
        self.assertIsNotNone(data["published_mock_test_id"])
        self.assertEqual(Question.objects.count(), 2)
