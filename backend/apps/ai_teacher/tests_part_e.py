"""Part E automated tests: One-question AI Teacher, adaptive explanations, root cause, descriptive evaluation, CBT recovery & security."""
from __future__ import annotations

from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from apps.exams.models import BoardAuthority, Chapter, Exam, ExamCategory, ExamConfigVersion, ExamStage, Subject, Topic
from apps.mock_tests.models import MockTestQuestion, MockTestTemplate
from apps.personalization.models import ChapterMastery
from apps.question_bank.models import PYQSource, Question, SourceType, VerificationStatus
from .models import TeachingAttempt

User = get_user_model()


class AITeacherPartETests(TestCase):
    def setUp(self):
        self.student_a = User.objects.create_user(email="pe_a@test.com", password="Password@123")
        self.student_b = User.objects.create_user(email="pe_b@test.com", password="Password@123")
        self.client_a = APIClient()
        self.client_a.force_authenticate(user=self.student_a)
        self.client_b = APIClient()
        self.client_b.force_authenticate(user=self.student_b)

        cat = ExamCategory.objects.create(slug="pe-cat", name="Engineering")
        auth = BoardAuthority.objects.create(code="PE_AUTH", name="NTA Test")
        self.exam = Exam.objects.create(category=cat, authority=auth, slug="pe-jee", name="JEE Test")
        ver = ExamConfigVersion.objects.create(exam=self.exam, version_number=1, label="2026", is_current=True)
        st = ExamStage.objects.create(version=ver, name="Mains")
        sub = Subject.objects.create(stage=st, name="Mathematics")
        ch = Chapter.objects.create(subject=sub, name="Calculus")
        self.topic = Topic.objects.create(chapter=ch, name="Derivatives")

        pyq_src = PYQSource.objects.create(exam=self.exam, year=2025, official_paper_ref="NTA-2025-S1")
        self.q_pyq = Question.objects.create(
            topic=self.topic,
            source_type=SourceType.VERIFIED_PYQ,
            verification_status=VerificationStatus.PUBLISHED,
            pyq_source=pyq_src,
            difficulty="easy",
            prompt_text="Derivative of x^2?",
            options_json=[{"key": "A", "text": "2x"}, {"key": "B", "text": "x"}],
            correct_option_key="A",
            explanation="By power rule d/dx(x^n) = n*x^(n-1).",
            marks=Decimal("4.00"),
        )
        self.q_ai = Question.objects.create(
            topic=self.topic,
            source_type=SourceType.AI_GENERATED,
            verification_status=VerificationStatus.PUBLISHED,
            difficulty="medium",
            prompt_text="Derivative of 3x^2?",
            options_json=[{"key": "A", "text": "6x"}, {"key": "B", "text": "3x"}],
            correct_option_key="A",
            marks=Decimal("4.00"),
        )
        self.q_outdated = Question.objects.create(
            topic=self.topic,
            source_type=SourceType.TEACHER_VERIFIED,
            verification_status=VerificationStatus.OUTDATED,
            is_outdated=True,
            prompt_text="Old outdated syllabus question",
            correct_option_key="A",
        )

    def test_one_question_teaching_flow_source_priority_and_root_cause(self):
        # Start session -> returns ONLY 1 question, never leaks correct_option_key, prioritizes verified PYQ
        r_start = self.client_a.post(
            "/api/v1/ai-teacher/sessions/start/",
            {"exam_slug": "pe-jee", "level": "intermediate", "language": "hi", "total_questions": 2},
            format="json",
        )
        self.assertEqual(r_start.status_code, 201)
        sid = r_start.data["data"]["session_id"]
        first_q = r_start.data["data"]["current_question"]
        self.assertEqual(first_q["id"], str(self.q_pyq.id))
        self.assertEqual(first_q["source_type"], SourceType.VERIFIED_PYQ)
        self.assertNotIn("correct_option_key", first_q)

        # Hint works
        r_hint = self.client_a.post(f"/api/v1/ai-teacher/sessions/{sid}/hint/")
        self.assertEqual(r_hint.status_code, 200)
        self.assertIn("Derivatives", r_hint.data["data"]["hint"])

        # Wrong answer #1 (fast guess <5s) -> classified as guessing, NOT permanent weakness
        r_ans1 = self.client_a.post(
            f"/api/v1/ai-teacher/sessions/{sid}/answer/",
            {"answer": "B", "time_taken_seconds": 3, "hint_used": False},
            format="json",
        )
        self.assertEqual(r_ans1.status_code, 200)
        self.assertFalse(r_ans1.data["data"]["explanation"]["is_correct"])
        self.assertEqual(r_ans1.data["data"]["explanation"]["root_cause"], "guessing")
        self.assertEqual(r_ans1.data["data"]["marks_obtained"], "0.00")
        # Next question must be q_ai (never outdated question!)
        next_q = r_ans1.data["data"]["next_question"]
        self.assertIsNotNone(next_q)
        self.assertEqual(next_q["id"], str(self.q_ai.id))
        self.assertEqual(next_q["source_type"], SourceType.AI_GENERATED)

        # Wrong answer #2 -> adapts level down to beginner + updates Part B mastery
        r_ans2 = self.client_a.post(
            f"/api/v1/ai-teacher/sessions/{sid}/answer/",
            {"answer": "B", "time_taken_seconds": 25},
            format="json",
        )
        self.assertEqual(r_ans2.status_code, 200)
        self.assertEqual(r_ans2.data["data"]["current_level"], "beginner")
        self.assertEqual(r_ans2.data["data"]["session_status"], "completed")
        self.assertEqual(r_ans2.data["data"]["explanation"]["root_cause"], "conceptual_mistake")
        self.assertEqual(TeachingAttempt.objects.filter(session_id=sid).count(), 2)
        cm = ChapterMastery.objects.get(user=self.student_a, chapter_name="Calculus")
        self.assertEqual(cm.attempts, 2)
        self.assertEqual(cm.classification, "weak")

        # Student B cannot access Student A's session
        self.assertEqual(self.client_b.get(f"/api/v1/ai-teacher/sessions/{sid}/").status_code, 404)
        self.assertEqual(self.client_b.get(f"/api/v1/ai-teacher/sessions/{sid}/history/").status_code, 404)

    def test_descriptive_evaluation_and_ocr_confirmation_gate(self):
        # Low OCR confidence -> refuses to guess marks!
        r_low = self.client_a.post(
            "/api/v1/ai-teacher/evaluate-descriptive/",
            {"student_text": "some blurry text", "expected_keywords": ["newton", "force"], "ocr_confidence": 0.45},
            format="json",
        )
        self.assertEqual(r_low.status_code, 200)
        self.assertTrue(r_low.data["data"]["needs_ocr_confirmation"])
        self.assertIsNone(r_low.data["data"]["marks_awarded"])

        # Good text -> rubric marks calculated deterministically
        r_good = self.client_a.post(
            "/api/v1/ai-teacher/evaluate-descriptive/",
            {
                "student_text": "According to Newton second law, force equals mass times acceleration using F=ma in SI units.",
                "expected_keywords": ["newton", "force", "acceleration"],
                "formula_terms": ["f=ma"],
                "max_marks": 10,
                "ocr_confidence": 0.92,
            },
            format="json",
        )
        self.assertEqual(r_good.status_code, 200)
        self.assertFalse(r_good.data["data"]["needs_ocr_confirmation"])
        self.assertGreater(float(r_good.data["data"]["marks_awarded"]), 5.0)
        self.assertTrue(r_good.data["data"]["is_ai_estimate"])

    def test_mock_test_modes_negative_marking_and_recovery(self):
        tpl = MockTestTemplate.objects.create(
            exam=self.exam,
            title="Daily Mini Calculus",
            test_mode="daily_mini",
            duration_minutes=15,
            marks_per_correct=Decimal("4.00"),
            negative_marks=Decimal("1.00"),
            is_published=True,
        )
        MockTestQuestion.objects.create(template=tpl, question=self.q_pyq, order=1)
        MockTestQuestion.objects.create(template=tpl, question=self.q_ai, order=2)

        r_start = self.client_a.post(f"/api/v1/mock-tests/{tpl.id}/start/")
        self.assertEqual(r_start.status_code, 201)
        attempt_id = r_start.data["data"]["attempt_id"]

        # Recover attempt -> server-authoritative remaining seconds + owner isolation
        r_rec = self.client_a.get(f"/api/v1/mock-tests/attempts/{attempt_id}/recover/")
        self.assertEqual(r_rec.status_code, 200)
        self.assertGreater(r_rec.data["data"]["remaining_seconds"], 0)
        self.assertEqual(self.client_b.get(f"/api/v1/mock-tests/attempts/{attempt_id}/recover/").status_code, 404)

        # Submit: 1 correct (+4), 1 wrong (-1) => net 3.00 / 8.00
        r_sub = self.client_a.post(
            f"/api/v1/mock-tests/attempts/{attempt_id}/submit/",
            {"answers": {str(self.q_pyq.id): "A", str(self.q_ai.id): "B"}},
            format="json",
        )
        self.assertEqual(r_sub.status_code, 200)
        self.assertEqual(r_sub.data["data"]["raw_score"], "3.00")
        self.assertEqual(r_sub.data["data"]["max_score"], "8.00")

    def test_unauthorized_blocked(self):
        anon = APIClient()
        self.assertIn(anon.post("/api/v1/ai-teacher/sessions/start/", {}).status_code, (401, 403))
        self.assertIn(anon.post("/api/v1/ai-teacher/evaluate-descriptive/", {}).status_code, (401, 403))
