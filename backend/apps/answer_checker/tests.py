"""Automated tests for answer_checker OCR confirmation gate, rubric persistence & owner isolation."""
from __future__ import annotations

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from apps.core.models import StoredFile
from .models import RubricEvaluation

User = get_user_model()


class AnswerCheckerIntegrationTests(TestCase):
    def setUp(self):
        self.student_a = User.objects.create_user(email="chk_a@test.com", password="Password@123")
        self.student_b = User.objects.create_user(email="chk_b@test.com", password="Password@123")
        self.client_a = APIClient()
        self.client_a.force_authenticate(user=self.student_a)
        self.client_b = APIClient()
        self.client_b.force_authenticate(user=self.student_b)
        self.sf = StoredFile.objects.create(
            owner_module="answer_checker",
            object_key="private/chk/answer.jpg",
            original_name="answer.jpg",
            content_type="image/jpeg",
            size_bytes=1234,
            is_private=True,
        )

    def test_ocr_confirmation_gate_and_rubric_evaluation(self):
        r_create = self.client_a.post(
            "/api/v1/answer-checker/submissions/",
            {"file_id": str(self.sf.id), "prompt_text": "Explain Newton's second law"},
            format="json",
        )
        self.assertEqual(r_create.status_code, 201)
        sub_id = r_create.data["data"]["id"]

        # Cross-student access blocked
        self.assertEqual(
            self.client_b.post(
                f"/api/v1/answer-checker/submissions/{sub_id}/evaluate/",
                {"expected_keywords": ["force"], "ocr_confidence": 0.9},
                format="json",
            ).status_code,
            404,
        )

        # Low OCR confidence refuses to guess marks
        r_low = self.client_a.post(
            f"/api/v1/answer-checker/submissions/{sub_id}/evaluate/",
            {"confirmed_text": "blurry", "expected_keywords": ["newton", "force"], "ocr_confidence": 0.5},
            format="json",
        )
        self.assertEqual(r_low.status_code, 200)
        self.assertTrue(r_low.data["data"]["needs_ocr_confirmation"])
        self.assertIsNone(r_low.data["data"]["marks_awarded"])

        # Confirmed high-confidence text persists RubricEvaluation
        r_ok = self.client_a.post(
            f"/api/v1/answer-checker/submissions/{sub_id}/evaluate/",
            {
                "confirmed_text": "Newton second law states force equals mass times acceleration F=ma.",
                "expected_keywords": ["newton", "force", "acceleration"],
                "formula_terms": ["f=ma"],
                "max_marks": 10,
                "ocr_confidence": 0.95,
            },
            format="json",
        )
        self.assertEqual(r_ok.status_code, 201)
        self.assertEqual(r_ok.data["data"]["status"], "evaluated")
        self.assertTrue(RubricEvaluation.objects.filter(submission_id=sub_id, is_ai_estimate=True).exists())
