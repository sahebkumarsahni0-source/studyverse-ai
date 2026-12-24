"""Tests for AI Core, AI Teacher privacy, Answer Checker disclaimers, and Analytics honesty."""
from __future__ import annotations

from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import CanonicalRole, User, UserRole
from apps.ai_core.models import AIUsageLog
from apps.analytics.models import TopicMasterySnapshot
from apps.answer_checker.models import HandwrittenSubmission, RubricEvaluation
from apps.core.models import StoredFile
from apps.exams.models import BoardAuthority, Chapter, Exam, ExamCategory, ExamConfigVersion, ExamStage, Subject, Topic


class Phases8To10Tests(TestCase):
    def setUp(self) -> None:
        self.client = APIClient()
        self.alice = User.objects.create_user(email="alice@example.com", password="Password123!")
        UserRole.objects.create(user=self.alice, role=CanonicalRole.STUDENT)
        self.bob = User.objects.create_user(email="bob@example.com", password="Password123!")
        UserRole.objects.create(user=self.bob, role=CanonicalRole.STUDENT)

    def test_ai_teacher_mock_flag_usage_log_and_owner_privacy(self) -> None:
        self.client.force_authenticate(user=self.alice)
        ask = self.client.post(
            "/api/v1/ai-teacher/ask/",
            {"prompt": "Explain Ohm's Law simply", "language": "hinglish"},
            format="json",
        )
        self.assertEqual(ask.status_code, 200)
        data = ask.json()["data"]
        self.assertTrue(data["is_simulated"])
        self.assertEqual(AIUsageLog.objects.count(), 1)
        conv_id = data["conversation_id"]

        # Alice can read her own chat
        self.assertEqual(self.client.get(f"/api/v1/ai-teacher/conversations/{conv_id}/").status_code, 200)

        # Bob CANNOT read Alice's private AI conversation
        self.client.force_authenticate(user=self.bob)
        self.assertEqual(self.client.get(f"/api/v1/ai-teacher/conversations/{conv_id}/").status_code, 404)

    def test_answer_checker_default_disclaimer_and_honest_missing_analytics(self) -> None:
        f = StoredFile.objects.create(
            owner_module="answer_checker", object_key="dev/sample.jpg", original_name="ans.jpg", content_type="image/jpeg"
        )
        sub = HandwrittenSubmission.objects.create(owner=self.alice, file=f)
        ev = RubricEvaluation.objects.create(submission=sub)
        self.assertTrue(ev.is_ai_estimate)
        self.assertIn("estimate", ev.disclaimer.lower())

        cat = ExamCategory.objects.create(slug="board", name="Board")
        auth = BoardAuthority.objects.create(code="BSEB", name="Bihar Board")
        exam = Exam.objects.create(category=cat, authority=auth, slug="bseb-10", name="BSEB 10th")
        ver = ExamConfigVersion.objects.create(exam=exam, version_number=1, label="2026")
        st = ExamStage.objects.create(version=ver, name="Final")
        subj = Subject.objects.create(stage=st, name="Science")
        chap = Chapter.objects.create(subject=subj, name="Electricity")
        topic = Topic.objects.create(chapter=chap, name="Ohm's Law")

        snap = TopicMasterySnapshot.objects.create(user=self.alice, topic=topic)
        self.assertIsNone(snap.accuracy_pct)
        self.assertEqual(snap.classification, "insufficient_data")
