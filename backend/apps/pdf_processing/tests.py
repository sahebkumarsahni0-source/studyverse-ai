"""End-to-end tests for PDF Processing Pipeline, AI Router Fallback, Hybrid Live Search & 16-Category Seeding."""
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.test import TestCase

from apps.accounts.models import User
from apps.ai_core.router import SUPPORTED_AI_CAPABILITIES, route_ai_request
from apps.content_ingestion.models import StudentExamProfile
from apps.core.models import StoredFile
from apps.exams.models import BoardAuthority, Exam, ExamCategory
from apps.integrations.models import IntegrationCategory, IntegrationConfiguration, IntegrationEnvironment, IntegrationProvider
from apps.knowledge_base.models import ContentOrigin, KBVerificationStatus, KnowledgeItem
from apps.knowledge_base.services import create_knowledge_item
from apps.search.services import assess_source_reliability, hybrid_knowledge_lookup
from .models import PDFDocument, PDFExtractedQuestion, PDFPageResult, PDFStudyProgress
from .services import (
    approve_and_publish_pdf_question,
    get_next_pdf_question_for_student,
    process_pdf_pages,
    validate_pdf_bytes,
)


class FinalIntegrationMasterTests(TestCase):
    def setUp(self):
        call_command("seed_integration_categories")
        self.cat = ExamCategory.objects.create(slug="school-f", name="School")
        self.board = BoardAuthority.objects.create(code="BSEB_F", name="BSEB")
        self.exam = Exam.objects.create(category=self.cat, authority=self.board, slug="class-10-f", name="Class 10")
        self.student = User.objects.create_user(email="stu_f@example.com", password="Password123!")
        StudentExamProfile.objects.create(
            user=self.student, exam=self.exam, label="Class 10", class_or_level="Class 10", is_active=True
        )
        self.admin = User.objects.create_user(email="adm_f@example.com", password="Password123!", is_staff=True)
        self.priv_file = StoredFile.objects.create(
            owner_module="pdf_processing",
            object_key="private/pdfs/sample_c10.pdf",
            original_name="sample_c10.pdf",
            content_type="application/pdf",
            is_private=True,
        )

    def test_16_integration_categories_seeded_honestly(self):
        self.assertEqual(IntegrationCategory.objects.count(), 16)
        pay_cat = IntegrationCategory.objects.get(slug="payment_gateway")
        self.assertTrue(pay_cat.is_non_idempotent)
        self.assertFalse(pay_cat.allows_auto_fallback)
        self.assertEqual(IntegrationConfiguration.objects.count(), 0)

    def test_ai_router_all_13_capabilities_and_honest_not_configured(self):
        self.assertEqual(len(SUPPORTED_AI_CAPABILITIES), 13)
        res = route_ai_request("doubt_solver", "Explain Ohm's Law", language="hi")
        self.assertEqual(res["provider_status"], "NOT_CONFIGURED")
        self.assertTrue(res["is_simulated"])

    def test_ai_router_fallback_on_primary_failure(self):
        env = IntegrationEnvironment.objects.get(name="production")
        cat = IntegrationCategory.objects.get(slug="ai_llm")
        p1 = IntegrationProvider.objects.create(category=cat, slug="gemini-test", name="Gemini", adapter_implemented=False)
        p2 = IntegrationProvider.objects.create(category=cat, slug="openai-test", name="OpenAI", adapter_implemented=False)
        IntegrationConfiguration.objects.create(
            name="Primary LLM", provider=p1, environment=env, model_name="gemini-2", is_primary=True, is_enabled=True, priority=1
        )
        IntegrationConfiguration.objects.create(
            name="Secondary LLM", provider=p2, environment=env, model_name="gpt-4o", is_primary=False, is_enabled=True, priority=2
        )
        res = route_ai_request("ai_teacher", "Newton's laws", simulate_primary_failure=True)
        self.assertTrue(res["used_fallback"])
        self.assertEqual(res["provider_slug"], "openai-test")
        self.assertEqual(res["fallback_chain"][0]["status"], "failed_simulated_error")

    def test_pdf_validation_private_storage_and_zero_silent_page_skip(self):
        self.assertFalse(validate_pdf_bytes(b"not a pdf")["valid"])
        valid = validate_pdf_bytes(b"%PDF-1.7 test content")
        self.assertTrue(valid["valid"])

        pub_file = StoredFile.objects.create(
            owner_module="pdf_processing",
            object_key="public/bad.pdf",
            original_name="bad.pdf",
            content_type="application/pdf",
            is_private=False,
        )
        with self.assertRaises(ValidationError):
            PDFDocument.objects.create(title="Bad", source_file=pub_file, sha256_hash=valid["sha256"])

        doc = PDFDocument.objects.create(
            title="Class 10 Science Model Paper",
            source_file=self.priv_file,
            uploaded_by=self.admin,
            exam=self.exam,
            class_or_level="Class 10",
            subject_name="Science",
            sha256_hash=valid["sha256"],
        )
        summary = process_pdf_pages(
            doc,
            [
                {
                    "page_number": 1,
                    "text": "Q1. SI unit of force is?\nA) Joule\nB) Newton\nC) Watt\nD) Pascal\nAnswer: B\nExplanation: Force is measured in Newton.",
                },
                {"page_number": 2, "text": "", "is_scanned": True},
                {"page_number": 3, "text": "", "error": "Corrupt font stream"},
            ],
        )
        self.assertEqual(summary["total_pages"], 3)
        self.assertEqual(summary["failed_pages"], 2)
        self.assertEqual(summary["status"], "partial_failure")
        self.assertEqual(PDFPageResult.objects.filter(document=doc).count(), 3)
        self.assertEqual(PDFPageResult.objects.get(document=doc, page_number=2).ocr_provider_status, "NOT_CONFIGURED")
        self.assertEqual(PDFExtractedQuestion.objects.filter(document=doc).count(), 1)

        # Publish to permanent Knowledge DB
        pq = PDFExtractedQuestion.objects.get(document=doc)
        approve_and_publish_pdf_question(
            pq,
            actor=self.admin,
            content_origin=ContentOrigin.TEACHER_VERIFIED,
            verification_status=KBVerificationStatus.SOURCE_VERIFIED,
        )
        self.assertEqual(pq.review_status, "published")
        self.assertEqual(KnowledgeItem.objects.count(), 1)

        # Student resume position tracking
        first = get_next_pdf_question_for_student(self.student, doc)
        self.assertFalse(first["done"])
        self.assertEqual(first["page_number"], 1)
        PDFStudyProgress.objects.filter(user=self.student, document=doc).update(last_page_number=1, last_question_index=1)
        after = get_next_pdf_question_for_student(self.student, doc)
        self.assertTrue(after["done"])

    def test_hybrid_db_first_search_and_honest_live_search_not_configured(self):
        rel_off = assess_source_reliability("https://ncert.nic.in/textbook.php")
        self.assertEqual(rel_off["reliability_tier"], "official_candidate")
        self.assertFalse(rel_off["auto_verified"])

        # Empty KB -> falls back to live search adapter -> honestly reports NOT_CONFIGURED
        empty_res = hybrid_knowledge_lookup(self.student, "Ohm Law resistance")
        self.assertEqual(empty_res["live_search_status"], "NOT_CONFIGURED")
        self.assertEqual(empty_res["live_results"], [])

        # Populate verified KB item -> DB hit prevents unnecessary live search
        create_knowledge_item(
            title="Ohm Law",
            content_origin=ContentOrigin.VERIFIED_OFFICIAL,
            verification_status=KBVerificationStatus.OFFICIAL_VERIFIED,
            exam=self.exam,
            class_or_level="Class 10",
            subject_name="Science",
            question_text="Ohm Law states V = I * R resistance voltage current.",
            correct_answer="V=IR",
            source_name="NCERT",
        )
        hit_res = hybrid_knowledge_lookup(self.student, "Ohm Law resistance")
        self.assertEqual(hit_res["source_used"], "permanent_knowledge_db")
        self.assertEqual(hit_res["live_search_status"], "NOT_NEEDED")
        self.assertGreaterEqual(len(hit_res["knowledge_db_hits"]), 1)
