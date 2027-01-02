"""Automated tests for All-India & Student-Gap Admin Control Center endpoints."""
from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.community.models import DoubtThread


class AllIndiaAdminSuiteTests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(
            email="admin_allindia@studyverse.in",
            password="StrongAdminPassword@2027",
            full_name="Saheb Admin",
        )
        self.student = User.objects.create_user(
            email="student_allindia@studyverse.in",
            password="StudentPassword@2027",
            full_name="Riya Student",
        )
        self.admin_client = APIClient()
        self.admin_client.force_authenticate(user=self.admin)
        self.student_client = APIClient()
        self.student_client.force_authenticate(user=self.student)

    def test_student_cannot_access_all_india_admin(self):
        res = self.student_client.get("/api/v1/admin-center/all-india/summary/")
        self.assertEqual(res.status_code, 403)

    def test_admin_all_india_summary_returns_real_metrics_and_12_languages(self):
        res = self.admin_client.get("/api/v1/admin-center/all-india/summary/")
        self.assertEqual(res.status_code, 200)
        data = res.json()["data"]
        self.assertEqual(data["supported_languages_count"], 12)
        self.assertEqual(len(data["modules_status"]), 11)
        self.assertIn("support_tickets_open", data["metrics"])

    def test_admin_current_affairs_crud(self):
        create = self.admin_client.post(
            "/api/v1/admin-center/all-india/current-affairs/",
            {
                "title": "BPSC 71st Prelims Official Notice",
                "summary": "Official exam schedule published on BPSC portal.",
                "language": "hi",
                "primary_source_name": "BPSC",
                "primary_source_url": "https://www.bpsc.bih.nic.in/",
                "is_published": True,
            },
            format="json",
        )
        self.assertEqual(create.status_code, 201)
        art_id = create.json()["data"]["article"]["id"]

        toggle = self.admin_client.post(
            f"/api/v1/admin-center/all-india/current-affairs/{art_id}/action/",
            {"action": "toggle_publish"},
            format="json",
        )
        self.assertEqual(toggle.status_code, 200)
        self.assertFalse(toggle.json()["data"]["is_published"])

        delete = self.admin_client.post(
            f"/api/v1/admin-center/all-india/current-affairs/{art_id}/action/",
            {"action": "delete"},
            format="json",
        )
        self.assertEqual(delete.status_code, 200)

    def test_admin_community_moderation_and_important_question_add(self):
        thread = DoubtThread.objects.create(
            author=self.student,
            title="Quadratic Formula Doubt",
            body="How to find discriminant?",
        )
        mod = self.admin_client.post(
            f"/api/v1/admin-center/all-india/community/{thread.id}/action/",
            {"action": "toggle_hide"},
            format="json",
        )
        self.assertEqual(mod.status_code, 200)
        self.assertTrue(mod.json()["data"]["is_hidden"])

        iq = self.admin_client.post(
            "/api/v1/admin-center/all-india/important-questions/",
            {
                "prompt_text": "What is the SI unit of Force?",
                "prompt_text_hi": "बल का SI मात्रक क्या है?",
                "difficulty": "easy",
                "question_type": "mcq",
                "option_a": "Newton",
                "option_b": "Joule",
                "option_c": "Watt",
                "option_d": "Pascal",
                "correct_option_key": "A",
                "explanation": "Force = mass x acceleration (Newton).",
                "explanation_hi": "बल का SI मात्रक न्यूटन है।",
            },
            format="json",
        )
        self.assertEqual(iq.status_code, 201)
        listing = self.admin_client.get("/api/v1/admin-center/all-india/important-questions/")
        self.assertEqual(listing.status_code, 200)
        self.assertGreaterEqual(len(listing.json()["data"]["questions"]), 1)

    def test_admin_seed_all_india_catalog_populates_classes_and_exams(self):
        res = self.admin_client.post("/api/v1/admin-center/all-india/seed-catalog/", {}, format="json")
        self.assertEqual(res.status_code, 200)
        totals = res.json()["data"]["totals"]
        self.assertGreaterEqual(totals["categories"], 10)
        self.assertGreaterEqual(totals["exams"], 20)
        self.assertGreaterEqual(totals["subjects"], 50)
        self.assertGreaterEqual(totals["topics"], 150)

    def test_admin_direct_pdf_and_image_upload(self):
        from django.core.files.uploadedfile import SimpleUploadedFile

        pdf_file = SimpleUploadedFile("notes.pdf", b"%PDF-1.4 sample pdf content", content_type="application/pdf")
        res_pdf = self.admin_client.post("/api/v1/admin-center/upload-media/", {"file": pdf_file}, format="multipart")
        self.assertEqual(res_pdf.status_code, 201)
        pdf_fname = res_pdf.json()["data"]["filename"]
        serve_pdf = self.student_client.get(f"/api/v1/admin-center/media/{pdf_fname}")
        self.assertEqual(serve_pdf.status_code, 200)

        png_bytes = b"\x89PNG\r\n\x1a\n" + b"\x00" * 32
        img_file = SimpleUploadedFile("banner.png", png_bytes, content_type="image/png")
        res_img = self.admin_client.post("/api/v1/admin-center/upload-media/", {"file": img_file}, format="multipart")
        self.assertEqual(res_img.status_code, 201)
        img_fname = res_img.json()["data"]["filename"]
        serve_img = self.student_client.get(f"/api/v1/admin-center/media/{img_fname}")
        self.assertEqual(serve_img.status_code, 200)
