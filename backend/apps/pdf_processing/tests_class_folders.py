"""Tests for Class-wise & Exam-wise PDF Folder Isolation and Official Public Library."""
from __future__ import annotations

from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User


class ClassWisePDFLibraryTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.student = User.objects.create_user(
            email="class10_student@studyverse.test",
            password="StrongPassword123!",
            full_name="Class 10 Student",
        )
        self.admin = User.objects.create_user(
            email="pdf_admin@studyverse.test",
            password="AdminPassword123!",
            full_name="Saheb Admin",
            is_staff=True,
        )

    def test_class_10_student_only_sees_class_10_pdfs_zero_mixing(self):
        self.client.force_authenticate(user=self.student)
        res = self.client.get("/api/v1/pdf/student/library/?class_or_level=Class+10&exam=bihar-board")
        self.assertEqual(res.status_code, 200)
        docs = res.json()["data"]["documents"]
        self.assertGreaterEqual(len(docs), 4)
        for d in docs:
            self.assertEqual(d["class_or_level"], "Class 10")
            self.assertTrue(d["pdf_url"].startswith("https://"))

    def test_admin_folder_manager_separates_classes_and_adds_into_exact_folder(self):
        self.client.force_authenticate(user=self.admin)
        f_res = self.client.get("/api/v1/pdf/admin/library-folders/")
        self.assertEqual(f_res.status_code, 200)
        folders = f_res.json()["data"]["folders"]
        folder_classes = {f["class_or_level"] for f in folders}
        self.assertIn("Class 10", folder_classes)
        self.assertIn("Class 12", folder_classes)
        self.assertIn("Competitive", folder_classes)

        # Admin adds a Bihar Board Class 10 Maths VVI PDF directly into Class 10 folder
        add_res = self.client.post(
            "/api/v1/pdf/admin/library-resources/",
            {
                "title": "Bihar Board Class 10 Maths VVI Formula Sheet",
                "exam_slug": "bihar-board",
                "exam_name": "Bihar Board (BSEB)",
                "class_or_level": "Class 10",
                "subject_name": "Mathematics",
                "pdf_url": "https://ncert.nic.in/textbook.php?jemh1=10-15",
            },
            format="json",
        )
        self.assertEqual(add_res.status_code, 201)

        # Class 12 folder does NOT contain the Class 10 PDF
        c12 = self.client.get("/api/v1/pdf/admin/library-folders/?class_or_level=Class+12").json()["data"]["resources"]
        self.assertFalse(any("Bihar Board Class 10" in r["title"] for r in c12))
