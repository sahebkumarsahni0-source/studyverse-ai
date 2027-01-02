"""Automated tests for Monthly Live Mega Prize Test + Mandatory 1-Day Advance Registration Gate."""
from __future__ import annotations

from datetime import timedelta
from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from apps.accounts.models import User
from apps.mock_tests.models import MonthlyLiveTest


class MonthlyLivePrizeTestSuite(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.student_reg = User.objects.create_user(
            email="registered_student@studyverse.test",
            password="StrongPassword123!",
            full_name="Aman Kumar",
        )
        self.student_unreg = User.objects.create_user(
            email="unregistered_student@studyverse.test",
            password="StrongPassword123!",
            full_name="Ravi Kumar",
        )

    def test_1_day_form_gate_only_registered_can_join_and_win_prize(self):
        # 1. Fetch auto-seeded current Monthly Live Test while registration is open
        self.client.force_authenticate(user=self.student_reg)
        cur = self.client.get("/api/v1/mock-tests/monthly-live/current/")
        self.assertEqual(cur.status_code, 200)
        data = cur.json()["data"]
        test_id = data["live_test"]["id"]
        self.assertTrue(data["can_register"])
        self.assertFalse(data["can_join_live_test"])
        self.assertEqual(data["live_test"]["prize_rank_1_inr"], "50000.00")

        # 2. Student 1 fills the 1-day advance registration form
        reg_res = self.client.post(
            f"/api/v1/mock-tests/monthly-live/{test_id}/register/",
            {
                "full_name": "Aman Kumar",
                "phone": "9876543210",
                "target_exam": "BPSC 71st CCE",
                "state_district": "Motihari, Bihar",
            },
            format="json",
        )
        self.assertEqual(reg_res.status_code, 201)
        self.assertTrue(reg_res.json()["data"]["is_registered"])
        self.assertTrue(reg_res.json()["data"]["registration"]["admit_card_no"].startswith("SV"))

        # 3. Advance clock: registration closed 1 day ago, exam is now LIVE!
        now = timezone.now()
        MonthlyLiveTest.objects.filter(id=test_id).update(
            registration_closes_at=now - timedelta(days=1),
            exam_starts_at=now - timedelta(minutes=5),
            exam_ends_at=now + timedelta(hours=2),
        )

        # 4. Unregistered Student 2 CANNOT register (closed) and CANNOT see/use Join Live Test!
        self.client.force_authenticate(user=self.student_unreg)
        unreg_state = self.client.get("/api/v1/mock-tests/monthly-live/current/").json()["data"]
        self.assertFalse(unreg_state["is_registered"])
        self.assertFalse(unreg_state["can_register"])
        self.assertFalse(unreg_state["can_join_live_test"])

        late_reg = self.client.post(
            f"/api/v1/mock-tests/monthly-live/{test_id}/register/",
            {"full_name": "Ravi Kumar", "phone": "9123456789", "target_exam": "SSC CGL"},
            format="json",
        )
        self.assertEqual(late_reg.status_code, 400)
        self.assertEqual(late_reg.json()["error"]["code"], "REGISTRATION_CLOSED")

        blocked_join = self.client.post(f"/api/v1/mock-tests/monthly-live/{test_id}/join/", {}, format="json")
        self.assertEqual(blocked_join.status_code, 403)
        self.assertEqual(blocked_join.json()["error"]["code"], "REGISTRATION_REQUIRED")

        # 5. Registered Student 1 SEES can_join_live_test=True, joins cleanly (NO answer keys leaked!), and submits
        self.client.force_authenticate(user=self.student_reg)
        reg_state = self.client.get("/api/v1/mock-tests/monthly-live/current/").json()["data"]
        self.assertTrue(reg_state["can_join_live_test"])

        join_res = self.client.post(f"/api/v1/mock-tests/monthly-live/{test_id}/join/", {}, format="json")
        self.assertEqual(join_res.status_code, 200)
        questions = join_res.json()["data"]["questions"]
        self.assertEqual(len(questions), 10)
        self.assertNotIn("answer", questions[0])  # Anti-cheat: answer never leaked

        sub_res = self.client.post(
            f"/api/v1/mock-tests/monthly-live/{test_id}/submit/",
            {"answers": {"mlq_1": "B", "mlq_2": "C", "mlq_3": "B", "mlq_4": "A"}},  # 3 right (+12), 1 wrong (-1) = 11.00
            format="json",
        )
        self.assertEqual(sub_res.status_code, 200)
        res_data = sub_res.json()["data"]
        self.assertTrue(res_data["has_submitted"])
        self.assertEqual(res_data["my_result"]["score"], "11.00")
        self.assertEqual(res_data["my_result"]["rank"], 1)
        self.assertEqual(res_data["leaderboard"][0]["prize_inr"], "50000.00")
