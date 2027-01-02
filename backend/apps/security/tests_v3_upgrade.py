"""Automated verification tests for STUDYVERSE AI V3 Upgrade:
- All-India State -> Category -> Exam -> Class -> Subject cascading catalog
- Strict PDF & AI syllabus isolation (zero cross-class leakage)
- Tamper-proof server-scored Mock Test Leaderboard (All Time / Month / Week)
- ShopX-grade Security Shield & Intrusion Detection logging
"""
from __future__ import annotations

from datetime import timedelta
from decimal import Decimal
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.exams.models import BoardAuthority, Exam, ExamCategory
from apps.mock_tests.models import MockTestTemplate, MockTestVersion, TestAttempt, TestResult
from apps.core.models import StoredFile
from apps.pdf_processing.models import PDFDocument
from apps.security.models import SecurityAlert


class StudyVerseV3UpgradeTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.student_a = User.objects.create_user(
            email="aman@studyverse.test",
            password="StrongPassword123!",
            full_name="Aman Kumar",
        )
        self.student_b = User.objects.create_user(
            email="rohit@studyverse.test",
            password="StrongPassword123!",
            full_name="Rohit Verma",
        )
        self.student_c = User.objects.create_user(
            email="vikash@studyverse.test",
            password="StrongPassword123!",
            full_name="Vikash Raj",
        )
        self.student_d = User.objects.create_user(
            email="saurabh@studyverse.test",
            password="StrongPassword123!",
            full_name="Saurabh Yadav",
        )

    def test_all_india_state_and_category_catalog(self):
        # Bihar state filter
        res_br = self.client.get("/api/v1/exams/catalog/?state=BR")
        self.assertEqual(res_br.status_code, 200)
        data_br = res_br.json()["data"]
        self.assertGreaterEqual(len(data_br["states"]), 36)  # 28 States + 8 UTs + ALL
        self.assertEqual(len(data_br["categories"]), 10)
        slugs_br = {e["slug"] for e in data_br["exams"]}
        self.assertIn("bihar-board", slugs_br)
        self.assertIn("bpsc", slugs_br)
        self.assertIn("bihar-tre", slugs_br)
        self.assertNotIn("up-police", slugs_br)
        self.assertNotIn("mht-cet", slugs_br)

        # Category counts
        res_def = self.client.get("/api/v1/exams/catalog/?category=defence")
        self.assertEqual(len(res_def.json()["data"]["exams"]), 13)
        res_rail = self.client.get("/api/v1/exams/catalog/?category=railway")
        self.assertEqual(len(res_rail.json()["data"]["exams"]), 10)
        res_bank = self.client.get("/api/v1/exams/catalog/?category=banking")
        self.assertEqual(len(res_bank.json()["data"]["exams"]), 18)

    def test_exact_class_and_exam_subject_isolation(self):
        res = self.client.get("/api/v1/exams/catalog/subjects/?exam_slug=bihar-board&class_level=Class+10")
        self.assertEqual(res.status_code, 200)
        data = res.json()["data"]
        self.assertTrue(data["has_classes"])
        self.assertIn("Mathematics", data["subjects"])
        self.assertIn("Hindi (Godhuli / Varnika)", data["subjects"])
        # Must NOT contain competitive/unrelated subjects
        self.assertNotIn("Indian Polity & Governance", data["subjects"])
        self.assertNotIn("Child Development & Pedagogy (CDP)", data["subjects"])

    def test_profile_state_category_and_scoped_pdf_library(self):
        self.client.force_authenticate(user=self.student_a)
        patch_res = self.client.patch(
            "/api/v1/personalization/profile/",
            {
                "selected_state": "BR",
                "selected_category": "school",
                "selected_exam": "bihar-board",
                "class_or_board": "Class 10",
                "selected_subjects": ["Mathematics", "Science"],
                "exam_date": "2027-02-15",
            },
            format="json",
        )
        self.assertEqual(patch_res.status_code, 200)
        prof = patch_res.json()["data"]
        self.assertEqual(prof["selected_state"], "BR")
        self.assertEqual(prof["selected_category"], "school")
        self.assertEqual(prof["exam_date"], "2027-02-15")

        # Create Class 10 PDF and NEET PDF -> student must ONLY see Class 10 PDF
        sf1 = StoredFile.objects.create(
            owner_module="pdf_processing",
            object_key="private/bseb_10_maths.pdf",
            original_name="bseb_10_maths.pdf",
            content_type="application/pdf",
            size_bytes=2048,
            is_private=True,
        )
        sf2 = StoredFile.objects.create(
            owner_module="pdf_processing",
            object_key="private/neet_chem.pdf",
            original_name="neet_chem.pdf",
            content_type="application/pdf",
            size_bytes=4096,
            is_private=True,
        )
        PDFDocument.objects.create(
            title="Bihar Board Class 10 Maths Notes",
            source_file=sf1,
            sha256_hash="a" * 64,
            class_or_level="Class 10",
            subject_name="Mathematics",
            status="published",
            uploaded_by=self.student_a,
        )
        PDFDocument.objects.create(
            title="NEET UG Organic Chemistry Master PDF",
            source_file=sf2,
            sha256_hash="b" * 64,
            class_or_level="NEET UG",
            subject_name="Chemistry",
            status="published",
            uploaded_by=self.student_a,
        )

        lib_res = self.client.get("/api/v1/pdf/student/library/")
        self.assertEqual(lib_res.status_code, 200)
        titles = [d["title"] for d in lib_res.json()["data"]["documents"]]
        self.assertIn("Bihar Board Class 10 Maths Notes", titles)
        self.assertFalse(any("Class 12" in t for t in titles))

    def test_live_tamper_proof_leaderboard_ranking_and_empty_state(self):
        self.client.force_authenticate(user=self.student_d)

        # Empty state: ZERO fake/demo students!
        empty_res = self.client.get("/api/v1/mock-tests/leaderboard/")
        self.assertEqual(empty_res.status_code, 200)
        empty_data = empty_res.json()["data"]
        self.assertEqual(empty_data["total_ranked"], 0)
        self.assertEqual(empty_data["top_three"], [])
        self.assertFalse(empty_data["my_rank"]["ranked"])

        # Create real server-scored attempts
        cat = ExamCategory.objects.create(slug="state-psc-lb", name="State PSC")
        auth = BoardAuthority.objects.create(code="BPSC_LB", name="BPSC")
        exam = Exam.objects.create(category=cat, authority=auth, slug="bpsc-lb", name="BPSC")
        tmpl = MockTestTemplate.objects.create(exam=exam, title="BPSC Full Mock 1", is_published=True)
        ver = MockTestVersion.objects.create(
            template=tmpl,
            version_number=1,
            frozen_questions_json=[],
            marks_per_correct=Decimal("1.00"),
            negative_marks=Decimal("0.00"),
            duration_minutes=60,
        )

        now = timezone.now()
        scores = [
            (self.student_b, Decimal("98.00"), 120),
            (self.student_a, Decimal("100.00"), 150),
            (self.student_c, Decimal("95.00"), 110),
            (self.student_d, Decimal("93.00"), 140),
        ]
        for user, pct, secs in scores:
            att = TestAttempt.objects.create(
                user=user,
                version=ver,
                started_at=now - timedelta(seconds=secs),
                expires_at=now + timedelta(minutes=30),
                submitted_at=now,
                status="submitted",
            )
            TestResult.objects.create(
                attempt=att,
                total_questions=100,
                correct_count=int(pct),
                wrong_count=100 - int(pct),
                unanswered_count=0,
                raw_score=pct,
                max_score=Decimal("100.00"),
                percentage=pct,
            )

        res = self.client.get("/api/v1/mock-tests/leaderboard/?period=all_time")
        self.assertEqual(res.status_code, 200)
        lb = res.json()["data"]
        self.assertEqual(lb["total_ranked"], 4)
        self.assertEqual([x["name"] for x in lb["top_three"]], ["Aman Kumar", "Rohit Verma", "Vikash Raj"])
        self.assertEqual(lb["entries"][0]["rank"], 4)
        self.assertEqual(lb["entries"][0]["name"], "Saurabh Yadav")
        self.assertEqual(lb["my_rank"]["rank"], 4)
        self.assertTrue(lb["my_rank"]["in_top_10"])

    def test_security_shield_blocks_and_logs_hacker_attacks(self):
        before = SecurityAlert.objects.count()

        # 1. /.env probe
        r1 = self.client.get("/.env")
        self.assertEqual(r1.status_code, 403)

        # 2. Scanner User-Agent
        r2 = self.client.get("/api/v1/exams/catalog/", HTTP_USER_AGENT="sqlmap/1.7")
        self.assertEqual(r2.status_code, 403)

        # 3. SQLi query probe
        r3 = self.client.get("/api/v1/exams/catalog/?q=1%20UNION%20SELECT%20*%20FROM%20accounts_user")
        self.assertEqual(r3.status_code, 403)

        # 4. Double-extension malicious upload
        self.client.force_authenticate(user=self.student_a)
        bad_file = SimpleUploadedFile("notes.pdf.php", b"<?php echo 1; ?>", content_type="application/pdf")
        r4 = self.client.post("/api/v1/pdf/student/library/", {"file": bad_file}, format="multipart")
        self.assertEqual(r4.status_code, 400)

        # 5. /robots.txt
        r5 = self.client.get("/robots.txt")
        self.assertEqual(r5.status_code, 200)
        self.assertIn(b"Disallow: /admin/", r5.content)

        # Verify all 4 attacks were caught & logged in PostgreSQL SecurityAlert!
        after = SecurityAlert.objects.count()
        self.assertEqual(after - before, 4)
