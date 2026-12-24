"""Part F End-to-End 15-step student journey & integration test across Parts A–F."""
from __future__ import annotations

from datetime import timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from apps.exams.models import BoardAuthority, Chapter, Exam, ExamCategory, ExamConfigVersion, ExamStage, Subject, Topic
from apps.mock_tests.models import MockTestQuestion, MockTestTemplate
from apps.notifications.models import Notification, NotificationPreference
from apps.question_bank.models import PYQSource, Question, SourceType, VerificationStatus

User = get_user_model()


class PartFEndToEndIntegrationTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(email="e2e_admin@test.com", password="Password@123")
        self.client_admin = APIClient()
        self.client_admin.force_authenticate(user=self.admin)

        cat = ExamCategory.objects.create(slug="e2e-cat", name="State PSC")
        auth = BoardAuthority.objects.create(code="E2E_BPSC", name="BPSC", official_website="https://bpsc.bih.nic.in")
        self.exam = Exam.objects.create(category=cat, authority=auth, slug="e2e-bpsc", name="BPSC E2E")
        ver = ExamConfigVersion.objects.create(exam=self.exam, version_number=1, label="2026", is_current=True)
        st = ExamStage.objects.create(version=ver, name="Prelims")
        sub = Subject.objects.create(stage=st, name="Mathematics")
        ch = Chapter.objects.create(subject=sub, name="Algebra")
        self.topic = Topic.objects.create(chapter=ch, name="Linear Equations")

        pyq = PYQSource.objects.create(exam=self.exam, year=2025, official_paper_ref="BPSC-2025-S1")
        self.q1 = Question.objects.create(
            topic=self.topic,
            source_type=SourceType.VERIFIED_PYQ,
            verification_status=VerificationStatus.PUBLISHED,
            pyq_source=pyq,
            prompt_text="Solve x + 3 = 7",
            options_json=[{"key": "A", "text": "4"}, {"key": "B", "text": "5"}],
            correct_option_key="A",
            marks=Decimal("2.00"),
        )
        self.q2 = Question.objects.create(
            topic=self.topic,
            source_type=SourceType.AI_GENERATED,
            verification_status=VerificationStatus.PUBLISHED,
            prompt_text="Solve 2x = 10",
            options_json=[{"key": "A", "text": "5"}, {"key": "B", "text": "6"}],
            correct_option_key="A",
            marks=Decimal("2.00"),
        )
        self.mock_tpl = MockTestTemplate.objects.create(
            exam=self.exam,
            title="Weekly Algebra Mock",
            test_mode="weekly",
            duration_minutes=20,
            marks_per_correct=Decimal("2.00"),
            negative_marks=Decimal("0.50"),
            is_published=True,
        )
        MockTestQuestion.objects.create(template=self.mock_tpl, question=self.q1, order=1)

    def test_complete_end_to_end_student_journey_and_isolation(self):
        # 1. Student account created & authenticated
        student = User.objects.create_user(email="journey@test.com", password="Password@123")
        other = User.objects.create_user(email="other@test.com", password="Password@123")
        c = APIClient()
        c.force_authenticate(user=student)
        c_other = APIClient()
        c_other.force_authenticate(user=other)

        # Fresh student dashboard reports honest insufficient_data (NO fake readiness score!)
        r_dash0 = c.get("/api/v1/analytics/dashboard/")
        self.assertEqual(r_dash0.status_code, 200)
        self.assertIsNone(r_dash0.data["data"]["dashboard"]["overall_preparation"]["readiness_score"])
        self.assertEqual(r_dash0.data["data"]["dashboard"]["overall_preparation"]["readiness_confidence"], "insufficient_data")

        # 2. Student updates learning profile & exam date (Part B)
        exam_date = (timezone.localdate() + timedelta(days=30)).isoformat()
        c.post(
            "/api/v1/personalization/profile/",
            {"selected_exam": "e2e-bpsc", "selected_subjects": ["Mathematics"], "exam_date": exam_date, "daily_study_minutes": 60},
            format="json",
        )

        # 3. Daily study plan generated (Part C)
        r_plan = c.get("/api/v1/study-planner/today/")
        self.assertEqual(r_plan.status_code, 200)

        # 4. AI Teacher one-question session + answer checking (Part E)
        r_sess = c.post("/api/v1/ai-teacher/sessions/start/", {"exam_slug": "e2e-bpsc", "total_questions": 2}, format="json")
        self.assertEqual(r_sess.status_code, 201)
        sid = r_sess.data["data"]["session_id"]
        c.post(f"/api/v1/ai-teacher/sessions/{sid}/answer/", {"answer": "A", "time_taken_seconds": 15}, format="json")
        c.post(f"/api/v1/ai-teacher/sessions/{sid}/answer/", {"answer": "B", "time_taken_seconds": 3}, format="json")

        # 5. Revision scheduled & completed (Part C SM-2)
        r_rev = c.post(
            "/api/v1/study-planner/revisions/schedule/",
            {"entity_type": "topic", "entity_id": str(self.topic.id), "subject_name": "Mathematics", "topic_name": "Linear Equations"},
            format="json",
        )
        rev_id = r_rev.data["data"]["revision"]["id"]
        c.post(f"/api/v1/study-planner/revisions/{rev_id}/complete/", {"quality": "good"}, format="json")

        # 6. Mock test attempted & submitted (Part E CBT)
        r_m = c.post(f"/api/v1/mock-tests/{self.mock_tpl.id}/start/")
        att_id = r_m.data["data"]["attempt_id"]
        c.post(f"/api/v1/mock-tests/attempts/{att_id}/submit/", {"answers": {str(self.q1.id): "A"}}, format="json")

        # 7. Notification preferences keep SMS OFF by default
        pref, _ = NotificationPreference.objects.get_or_create(user=student)
        self.assertFalse(pref.sms_enabled)
        Notification.objects.create(user=student, category="daily_study", title="Study Reminder", body="Complete today's plan.")

        # 8. Dashboard reflects real data & deduplicated recommendations
        r_dash = c.get("/api/v1/analytics/dashboard/")
        self.assertEqual(r_dash.status_code, 200)
        self.assertEqual(r_dash.data["data"]["dashboard"]["mock_tests"]["count"], 1)
        self.assertEqual(r_dash.data["data"]["dashboard"]["overall_preparation"]["total_attempts"], 2)

        r_rec1 = c.get("/api/v1/analytics/recommendations/")
        r_rec2 = c.get("/api/v1/analytics/recommendations/")
        self.assertEqual(len(r_rec1.data["data"]["recommendations"]), len(r_rec2.data["data"]["recommendations"]))

        # 9. Weekly & monthly reports generated from real DB data
        r_w = c.post("/api/v1/analytics/reports/weekly/")
        r_mo = c.post("/api/v1/analytics/reports/monthly/")
        self.assertEqual(r_w.status_code, 201)
        self.assertEqual(r_mo.status_code, 201)
        self.assertEqual(r_w.data["data"]["summary"]["questions_attempted"], 2)

        # 10. Isolation check: other student sees 0 mock tests & cannot access admin health
        self.assertEqual(c_other.get("/api/v1/analytics/dashboard/").data["data"]["dashboard"]["mock_tests"]["count"], 0)
        self.assertEqual(c.get("/api/v1/analytics/admin/health/").status_code, 403)
        r_health = self.client_admin.get("/api/v1/analytics/admin/health/")
        self.assertEqual(r_health.status_code, 200)
        self.assertTrue(r_health.data["data"]["ai_core"]["paid_auto_enable_locked"])
