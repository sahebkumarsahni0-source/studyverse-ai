"""Comprehensive unit & integration tests for Automated Content Discovery, Extraction, Verification & Filtering."""
from __future__ import annotations

from datetime import date, timedelta
from django.core.management import call_command
from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import CanonicalRole, User, UserRole
from apps.exams.models import BoardAuthority, Chapter, Exam, ExamCategory, ExamConfigVersion, ExamStage, Subject, Topic
from apps.question_bank.models import SourceType
from .models import (
    ContentSource,
    ContentStatus,
    CurrentAffairsCandidate,
    DiscoveredDocument,
    ExtractedQuestionCandidate,
    StudentExamProfile,
)
from .services import (
    check_robots_txt_text,
    detect_document_change,
    evaluate_current_affairs_freshness,
    extract_questions_from_text,
    filter_candidates_for_student,
    promote_to_question_bank,
    run_ai_quality_checks,
)


class ContentIngestionTests(TestCase):
    def setUp(self) -> None:
        self.client = APIClient()
        call_command("seed_official_sources")
        self.admin = User.objects.create_superuser(email="ing_admin@example.com", password="AdminPassword123!")
        self.student = User.objects.create_user(email="ing_student@example.com", password="Password123!")
        UserRole.objects.create(user=self.student, role=CanonicalRole.STUDENT)

        self.src = ContentSource.objects.first()
        self.exam_9 = Exam.objects.get(slug="class-9")
        self.exam_12 = Exam.objects.get(slug="class-12-science")
        self.exam_police = Exam.objects.get(slug="bihar-police")

        ver = ExamConfigVersion.objects.create(exam=self.exam_9, version_number=1, label="2026")
        st = ExamStage.objects.create(version=ver, name="Final")
        subj = Subject.objects.create(stage=st, name="Science")
        chap = Chapter.objects.create(subject=subj, name="Motion")
        self.topic = Topic.objects.create(chapter=chap, name="Velocity")

        self.doc = DiscoveredDocument.objects.create(
            source=self.src,
            exam=self.exam_9,
            url="https://example.gov.in/sample-pyq-2025.pdf",
            content_type="pyq",
            year=2025,
            copyright_status="public_official",
        )

    def test_robots_txt_respected(self) -> None:
        robots = "User-agent: *\nDisallow: /private/\nAllow: /public/\n"
        self.assertFalse(check_robots_txt_text(robots, "https://example.gov.in/private/paper.pdf"))
        self.assertTrue(check_robots_txt_text(robots, "https://example.gov.in/public/paper.pdf"))

    def test_document_hash_change_triggers_reverification(self) -> None:
        self.assertFalse(detect_document_change(self.doc, b"version-1"))
        self.assertTrue(detect_document_change(self.doc, b"version-2-updated"))
        self.doc.refresh_from_db()
        self.assertTrue(self.doc.needs_reverification)

    def test_extract_hindi_and_english_questions_and_detect_duplicates(self) -> None:
        sample = """
Q1. What is the SI unit of velocity?
(A) m/s
(B) m/s^2
(C) N
(D) J
Answer: A
Explanation: Velocity is displacement per unit time.

प्रश्न 2. बल का SI मात्रक क्या है?
(A) न्यूटन
(B) जूल
(C) वाट
(D) पास्कल
Answer: A

Q3. What is the SI unit of velocity?
(A) m/s
(B) kg
"""
        cands = extract_questions_from_text(self.doc, sample)
        self.assertEqual(len(cands), 3)
        self.assertEqual(cands[0].language, "en")
        self.assertEqual(cands[1].language, "hi")
        self.assertTrue(cands[2].is_duplicate)
        self.assertEqual(cands[2].duplicate_of_id, cands[0].id)

    def test_ai_quality_checks_and_hard_block_on_ai_verified_pyq(self) -> None:
        cand = ExtractedQuestionCandidate.objects.create(
            document=self.doc,
            exam=self.exam_9,
            fingerprint_hash="fp_ai_test",
            question_text="Estimated practice question",
            options_json=[{"key": "A", "text": "1"}, {"key": "B", "text": "2"}],
            answer_key="A",
            source_type="ai_generated",
        )
        run_ai_quality_checks(cand)
        self.assertIn("missing_explanation", cand.quality_flags)
        self.assertEqual(cand.status, ContentStatus.AI_CHECKED)

        # AI-generated candidate can NEVER be promoted as VERIFIED PYQ!
        with self.assertRaises(ValueError):
            promote_to_question_bank(cand, reviewer_user=self.admin, topic=self.topic, mark_as_verified_pyq=True)

        # Original PYQ reviewed by human expert promotes cleanly
        pyq_cand = ExtractedQuestionCandidate.objects.create(
            document=self.doc,
            exam=self.exam_9,
            fingerprint_hash="fp_pyq_ok",
            question_text="Original PYQ question?",
            options_json=[{"key": "A", "text": "Yes"}, {"key": "B", "text": "No"}],
            answer_key="A",
            explanation="Verified solution.",
            source_type="original_pyq",
        )
        q = promote_to_question_bank(pyq_cand, reviewer_user=self.admin, topic=self.topic, mark_as_verified_pyq=True)
        self.assertEqual(q.source_type, SourceType.VERIFIED_PYQ)

    def test_stale_current_affairs_archived(self) -> None:
        old_news = CurrentAffairsCandidate.objects.create(
            document=self.doc,
            headline="Old announcement",
            summary="Happened last month",
            publication_date=date.today() - timedelta(days=30),
            source_url="https://pib.gov.in/old",
        )
        evaluate_current_affairs_freshness(old_news, max_age_days=14)
        old_news.refresh_from_db()
        self.assertTrue(old_news.is_stale)
        self.assertEqual(old_news.status, ContentStatus.ARCHIVED)

    def test_backend_enforced_student_exam_profile_filtering(self) -> None:
        ExtractedQuestionCandidate.objects.create(
            document=self.doc, exam=self.exam_9, fingerprint_hash="f9", question_text="Class 9 Q",
            subject_name="Science", status=ContentStatus.PUBLISHED
        )
        ExtractedQuestionCandidate.objects.create(
            document=self.doc, exam=self.exam_12, fingerprint_hash="f12p", question_text="Class 12 Physics Q",
            subject_name="Physics", status=ContentStatus.PUBLISHED
        )
        ExtractedQuestionCandidate.objects.create(
            document=self.doc, exam=self.exam_12, fingerprint_hash="f12h", question_text="Class 12 History Q",
            subject_name="History", status=ContentStatus.PUBLISHED
        )
        ExtractedQuestionCandidate.objects.create(
            document=self.doc, exam=self.exam_police, fingerprint_hash="fpol", question_text="Bihar Police Q",
            subject_name="GK", status=ContentStatus.PUBLISHED
        )

        p9 = StudentExamProfile.objects.create(user=self.student, exam=self.exam_9, label="Class 9", is_active=True)
        self.assertEqual(list(filter_candidates_for_student(self.student).values_list("question_text", flat=True)), ["Class 9 Q"])

        # Switch to Class 12 Science (Physics only)
        p12 = StudentExamProfile.objects.create(
            user=self.student, exam=self.exam_12, label="Class 12 Science", selected_subjects=["Physics"], is_active=True
        )
        p9.refresh_from_db()
        self.assertFalse(p9.is_active)
        self.assertEqual(list(filter_candidates_for_student(self.student).values_list("question_text", flat=True)), ["Class 12 Physics Q"])

        # Switch to Bihar Police
        self.client.force_authenticate(user=self.student)
        ppol = StudentExamProfile.objects.create(user=self.student, exam=self.exam_police, label="Bihar Police", is_active=False)
        self.assertEqual(self.client.post(f"/api/v1/ingestion/profiles/{ppol.id}/activate/").status_code, 200)
        res = self.client.get("/api/v1/ingestion/my-content/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual([x["question_text"] for x in res.json()["data"]["questions"]], ["Bihar Police Q"])

    def test_admin_stats_rbac_and_honest_zero_content_report(self) -> None:
        # Student denied admin ingestion controls
        self.client.force_authenticate(user=self.student)
        self.assertEqual(self.client.get("/api/v1/ingestion/sources/").status_code, 403)
        self.assertEqual(self.client.get("/api/v1/ingestion/stats/").status_code, 403)

        # Admin sees honest stats
        self.client.force_authenticate(user=self.admin)
        stats = self.client.get("/api/v1/ingestion/stats/")
        self.assertEqual(stats.status_code, 200)
        d = stats.json()["data"]
        self.assertEqual(d["official_sources"], 9)
        self.assertEqual(d["questions_verified"], 0)
        self.assertIn("ssc-cgl", d["exams_without_verified_content"])
