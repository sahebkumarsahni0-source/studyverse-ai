"""Automated tests for Unified Search, Account Data Export/Deletion Request & Admin Audit Logs."""
from __future__ import annotations

from django.contrib.auth import get_user_model
from django.test import TestCase
from rest_framework.test import APIClient

from apps.exams.models import BoardAuthority, Chapter, Exam, ExamCategory, ExamConfigVersion, ExamStage, Subject, Topic
from apps.question_bank.models import PYQSource, Question, SourceType, VerificationStatus
from apps.security.models import AuditLog

User = get_user_model()


class FinalCompletionRequirementsTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(email="fc_student@test.com", password="Password@123")
        self.admin = User.objects.create_superuser(email="fc_admin@test.com", password="Password@123")
        self.client_s = APIClient()
        self.client_s.force_authenticate(user=self.student)
        self.client_a = APIClient()
        self.client_a.force_authenticate(user=self.admin)

        cat = ExamCategory.objects.create(slug="fc-cat", name="State PSC")
        auth = BoardAuthority.objects.create(code="FC_BPSC", name="BPSC")
        self.exam = Exam.objects.create(category=cat, authority=auth, slug="fc-bpsc", name="BPSC Prelims")
        ver = ExamConfigVersion.objects.create(exam=self.exam, version_number=1, label="2026", is_current=True)
        st = ExamStage.objects.create(version=ver, name="Prelims")
        sub = Subject.objects.create(stage=st, name="History")
        ch = Chapter.objects.create(subject=sub, name="Ancient India")
        self.topic = Topic.objects.create(chapter=ch, name="Maurya Empire")
        pyq = PYQSource.objects.create(exam=self.exam, year=2024, official_paper_ref="BPSC-2024-S1")
        Question.objects.create(
            topic=self.topic,
            source_type=SourceType.VERIFIED_PYQ,
            verification_status=VerificationStatus.PUBLISHED,
            pyq_source=pyq,
            prompt_text="Who founded the Maurya Empire?",
            correct_option_key="A",
        )
        Question.objects.create(
            topic=self.topic,
            source_type=SourceType.AI_GENERATED,
            verification_status=VerificationStatus.PUBLISHED,
            prompt_text="AI Practice: Maurya Empire capital?",
            correct_option_key="A",
        )

    def test_unified_search_and_pyq_filter(self):
        r_all = self.client_s.get("/api/v1/search/?q=Maurya&page=1&page_size=10")
        self.assertEqual(r_all.status_code, 200)
        self.assertEqual(len(r_all.data["data"]["topics"]), 1)
        self.assertEqual(len(r_all.data["data"]["questions"]), 2)

        # PYQ-only filter must NEVER return AI-generated questions
        r_pyq = self.client_s.get("/api/v1/search/?q=Maurya&type=pyq")
        self.assertEqual(r_pyq.status_code, 200)
        self.assertEqual(len(r_pyq.data["data"]["questions"]), 1)
        self.assertEqual(r_pyq.data["data"]["questions"][0]["source_type"], SourceType.VERIFIED_PYQ)

    def test_account_export_deletion_and_admin_audit_logs(self):
        r_exp = self.client_s.get("/api/v1/accounts/export/")
        self.assertEqual(r_exp.status_code, 200)
        self.assertNotIn("password", str(r_exp.data["data"]["export"]["account"]).lower())

        # Student cannot access admin audit logs
        self.assertEqual(self.client_s.get("/api/v1/admin-center/audit-logs/").status_code, 403)

        # Account deletion request marks state & writes AuditLog
        r_del = self.client_s.post("/api/v1/accounts/delete-request/", {"reason": "Testing"}, format="json")
        self.assertEqual(r_del.status_code, 200)
        self.assertEqual(r_del.data["data"]["account_state"], "deletion_requested")
        self.assertTrue(AuditLog.objects.filter(action="account.deletion_requested").exists())

        # Admin can read filtered audit logs
        r_logs = self.client_a.get("/api/v1/admin-center/audit-logs/?action=account.")
        self.assertEqual(r_logs.status_code, 200)
        self.assertGreaterEqual(len(r_logs.data["data"]["logs"]), 1)
