"""Integration tests for Exams (Phase 5), Question Bank (Phase 6), and Mock Tests (Phase 7)."""
from __future__ import annotations

from decimal import Decimal
from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import CanonicalRole, User, UserRole
from apps.exams.models import (
    BoardAuthority,
    Chapter,
    Exam,
    ExamCategory,
    ExamConfigVersion,
    ExamStage,
    Subject,
    Topic,
)
from apps.question_bank.models import Question, SourceType, VerificationStatus
from .models import MockTestQuestion, MockTestTemplate


class ExamsQuestionsMockTestsIntegration(TestCase):
    def setUp(self) -> None:
        self.client = APIClient()
        self.student = User.objects.create_user(email="cbt@example.com", password="Password123!")
        UserRole.objects.create(user=self.student, role=CanonicalRole.STUDENT)
        self.other = User.objects.create_user(email="other@example.com", password="Password123!")
        UserRole.objects.create(user=self.other, role=CanonicalRole.STUDENT)

        self.cat = ExamCategory.objects.create(slug="state-psc", name="State PSC", name_hi="राज्य पीएससी", display_order=1)
        self.auth = BoardAuthority.objects.create(code="BPSC", name="Bihar Public Service Commission")
        self.exam = Exam.objects.create(category=self.cat, authority=self.auth, slug="bpsc-tre", name="BPSC TRE")
        self.ver = ExamConfigVersion.objects.create(
            exam=self.exam, version_number=1, label="2026 Pattern", is_current=True, is_locked=True
        )
        stage = ExamStage.objects.create(version=self.ver, name="Prelims", order=1)
        subj = Subject.objects.create(stage=stage, name="Mathematics", name_hi="गणित", order=1)
        chap = Chapter.objects.create(subject=subj, name="Algebra", name_hi="बीजगणित", order=1)
        self.topic = Topic.objects.create(chapter=chap, name="Linear Equations", name_hi="रैखिक समीकरण", order=1)

        self.q1 = Question.objects.create(
            topic=self.topic,
            source_type=SourceType.VERIFIED_PYQ,
            verification_status=VerificationStatus.PUBLISHED,
            prompt_text="2x = 10 => x = ?",
            options_json=[{"key": "A", "text": "3"}, {"key": "B", "text": "5"}],
            correct_option_key="B",
        )
        self.q2 = Question.objects.create(
            topic=self.topic,
            source_type=SourceType.AI_GENERATED,
            verification_status=VerificationStatus.PUBLISHED,
            prompt_text="3x = 9 => x = ?",
            options_json=[{"key": "A", "text": "3"}, {"key": "B", "text": "6"}],
            correct_option_key="A",
        )
        self.q3 = Question.objects.create(
            topic=self.topic,
            source_type=SourceType.TEACHER_VERIFIED,
            verification_status=VerificationStatus.PUBLISHED,
            prompt_text="5x = 20 => x = ?",
            options_json=[{"key": "A", "text": "4"}, {"key": "B", "text": "5"}],
            correct_option_key="A",
        )
        self.draft_q = Question.objects.create(
            topic=self.topic,
            source_type=SourceType.AI_GENERATED,
            verification_status=VerificationStatus.DRAFT,
            prompt_text="Draft secret question",
            options_json=[],
            correct_option_key="A",
        )

        self.tpl = MockTestTemplate.objects.create(
            exam=self.exam,
            title="BPSC Maths Mini Mock",
            duration_minutes=30,
            marks_per_correct=Decimal("2.00"),
            negative_marks=Decimal("0.50"),
            is_published=True,
        )
        MockTestQuestion.objects.create(template=self.tpl, question=self.q1, order=1)
        MockTestQuestion.objects.create(template=self.tpl, question=self.q2, order=2)
        MockTestQuestion.objects.create(template=self.tpl, question=self.q3, order=3)

    def test_locked_exam_version_is_immutable(self) -> None:
        self.ver.label = "Tampered"
        with self.assertRaises(ValueError):
            self.ver.save()

    def test_exam_syllabus_endpoint(self) -> None:
        res = self.client.get("/api/v1/exams/bpsc-tre/syllabus/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["data"]["stages"][0]["subjects"][0]["chapters"][0]["topics"][0]["name"], "Linear Equations")

    def test_question_bank_separates_source_types_and_hides_drafts(self) -> None:
        res = self.client.get("/api/v1/questions/?source_type=verified_pyq")
        self.assertEqual(res.status_code, 200)
        qs = res.json()["data"]["questions"]
        self.assertEqual(len(qs), 1)
        self.assertEqual(qs[0]["source_type"], "verified_pyq")
        all_res = self.client.get("/api/v1/questions/")
        prompts = [x["prompt_text"] for x in all_res.json()["data"]["questions"]]
        self.assertNotIn("Draft secret question", prompts)

    def test_mock_test_decimal_scoring_and_answer_key_protection(self) -> None:
        self.client.force_authenticate(user=self.student)
        start = self.client.post(f"/api/v1/mock-tests/{self.tpl.id}/start/")
        self.assertEqual(start.status_code, 201)
        payload = start.json()["data"]
        self.assertNotIn("correct_option_key", str(payload))
        attempt_id = payload["attempt_id"]

        # Owner isolation: another student cannot submit someone else's attempt
        self.client.force_authenticate(user=self.other)
        self.assertEqual(
            self.client.post(f"/api/v1/mock-tests/attempts/{attempt_id}/submit/", {"answers": {}}, format="json").status_code,
            404,
        )

        # Correct = q1 (2.00), Wrong = q2 (-0.50), Unanswered = q3 (0.00) -> raw = 1.50 / 6.00 = 25.00%
        self.client.force_authenticate(user=self.student)
        submit = self.client.post(
            f"/api/v1/mock-tests/attempts/{attempt_id}/submit/",
            {"answers": {str(self.q1.id): "B", str(self.q2.id): "B"}},
            format="json",
        )
        self.assertEqual(submit.status_code, 200)
        d = submit.json()["data"]
        self.assertEqual(d["correct_count"], 1)
        self.assertEqual(d["wrong_count"], 1)
        self.assertEqual(d["unanswered_count"], 1)
        self.assertEqual(d["raw_score"], "1.50")
        self.assertEqual(d["max_score"], "6.00")
        self.assertEqual(d["percentage"], "25.00")

        # Second submit must be blocked
        dup = self.client.post(f"/api/v1/mock-tests/attempts/{attempt_id}/submit/", {"answers": {}}, format="json")
        self.assertEqual(dup.status_code, 400)
        self.assertEqual(dup.json()["error"]["code"], "ALREADY_SUBMITTED")
