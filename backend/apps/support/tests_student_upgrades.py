"""End-to-end tests for Photo Doubt Solver, Offline Revision Vault & 1-Tap Direct Support."""
from __future__ import annotations

import base64
from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import User

# Minimal valid 1x1 transparent PNG bytes
TINY_PNG_B64 = base64.b64encode(
    b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x06\x00\x00\x00\x1f\x15\xc4\x89"
    b"\x00\x00\x00\nIDATx\x9cc\x00\x01\x00\x00\x05\x00\x01\r\n-\xb4\x00\x00\x00\x00IEND\xaeB`\x82"
).decode("ascii")


class StudentGapUpgradesTests(TestCase):
    def setUp(self):
        self.student = User.objects.create_user(
            email="student_upgrade@studyverse.ai",
            password="StrongPassword@123",
            full_name="Aarav Kumar",
        )
        self.other_student = User.objects.create_user(
            email="other_student@studyverse.ai",
            password="StrongPassword@123",
            full_name="Riya Sharma",
        )
        self.admin = User.objects.create_superuser(
            email="admin_support@studyverse.ai",
            password="AdminPassword@123",
            full_name="Saheb Admin",
        )
        self.client_student = APIClient()
        self.client_student.force_authenticate(user=self.student)
        self.client_other = APIClient()
        self.client_other.force_authenticate(user=self.other_student)
        self.client_admin = APIClient()
        self.client_admin.force_authenticate(user=self.admin)

    def test_photo_doubt_validation_and_solve(self):
        # Invalid bytes rejected
        bad = self.client_student.post(
            "/api/v1/ai-teacher/photo-doubt/",
            {"image_base64": base64.b64encode(b"not-an-image").decode("ascii")},
            format="json",
        )
        self.assertEqual(bad.status_code, 400)

        # Valid PNG photo with caption succeeds
        ok = self.client_student.post(
            "/api/v1/ai-teacher/photo-doubt/",
            {
                "image_base64": f"data:image/png;base64,{TINY_PNG_B64}",
                "question_text": "Solve 2x + 5 = 15",
                "language": "hi",
                "subject": "Mathematics",
            },
            format="json",
        )
        self.assertEqual(ok.status_code, 200)
        data = ok.json()["data"]
        self.assertTrue(data["can_save_offline"])
        self.assertTrue(len(data["reply"]) > 10)
        self.assertTrue(data["conversation_id"])

    def test_offline_revision_vault_crud_and_isolation(self):
        create = self.client_student.post(
            "/api/v1/offline/vault/",
            {
                "item_type": "doubt",
                "title": "Quadratic Formula Doubt",
                "subject": "Maths",
                "content_text": "x = (-b +/- sqrt(b^2 - 4ac)) / 2a",
            },
            format="json",
        )
        self.assertEqual(create.status_code, 201)
        item_id = create.json()["data"]["item"]["id"]

        listed = self.client_student.get("/api/v1/offline/vault/?item_type=doubt")
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(listed.json()["data"]["count"], 1)

        # Other student cannot toggle or delete
        forbidden_toggle = self.client_other.post(f"/api/v1/offline/vault/{item_id}/toggle-mastered/")
        self.assertEqual(forbidden_toggle.status_code, 404)

        # Owner can toggle mastered & delete
        toggled = self.client_student.post(f"/api/v1/offline/vault/{item_id}/toggle-mastered/")
        self.assertEqual(toggled.status_code, 200)
        self.assertTrue(toggled.json()["data"]["item"]["is_mastered"])

        deleted = self.client_student.post(f"/api/v1/offline/vault/{item_id}/delete/")
        self.assertEqual(deleted.status_code, 200)
        self.assertTrue(deleted.json()["data"]["deleted"])

    def test_direct_support_config_tickets_and_admin_reply(self):
        cfg = self.client_student.get("/api/v1/support/config/")
        self.assertEqual(cfg.status_code, 200)
        self.assertIn("https://wa.me/", cfg.json()["data"]["whatsapp_url"])

        created = self.client_student.post(
            "/api/v1/support/tickets/",
            {
                "category": "payment",
                "subject": "UPI plan activation check",
                "message": "Maine 499 plan liya hai, status verify kar dijiye.",
            },
            format="json",
        )
        self.assertEqual(created.status_code, 201)
        ticket_id = created.json()["data"]["ticket"]["id"]
        self.assertEqual(created.json()["data"]["ticket"]["priority"], "high")

        # Student cannot access admin support desk
        blocked = self.client_student.get("/api/v1/support/admin/tickets/")
        self.assertEqual(blocked.status_code, 403)

        # Admin lists & replies
        admin_list = self.client_admin.get("/api/v1/support/admin/tickets/")
        self.assertEqual(admin_list.status_code, 200)
        self.assertEqual(admin_list.json()["data"]["count"], 1)

        replied = self.client_admin.post(
            f"/api/v1/support/admin/tickets/{ticket_id}/reply/",
            {"reply": "Aapka Pro 499 plan activate ho gaya hai!", "status": "resolved"},
            format="json",
        )
        self.assertEqual(replied.status_code, 200)
        self.assertEqual(replied.json()["data"]["ticket"]["status"], "resolved")
        self.assertEqual(len(replied.json()["data"]["ticket"]["messages"]), 2)
