"""Automated verification tests for STUDYVERSE AI V4 Enterprise Upgrade:
- 5 Clean Profit-Protected Plans (₹0 Free, ₹199, ₹499, ₹999, ₹2999 VIP Live Class) + Razorpay HMAC-SHA256 webhook activation
- 30-Day Signed Bearer Token Persistent Auth (stays logged in even when cookies are cleared)
- Free -> Upgrade Required (402) AI Ticket Quota Gate
- 10-Digit Indian Phone OTP Validator + Zero-Repeat-OTP Trusted-Device Instant Login
- Google OAuth Readiness + Personalized Study Reminder Notifications
"""
from __future__ import annotations

import hashlib
import hmac
import json
import os
from unittest.mock import patch

from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.auth_extras import make_trusted_device_token
from apps.accounts.models import User
from apps.ai_teacher.models import AIConversation, AIMessage


class StudyVerseV4EnterpriseTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.student = User.objects.create_user(
            email="student_v4@studyverse.test",
            password="StrongPassword123!",
            full_name="Saheb Student",
        )

    def test_5_clean_profit_protected_plans_and_razorpay_webhook_activation(self):
        res = self.client.get("/api/v1/billing/plans/")
        self.assertEqual(res.status_code, 200)
        plans = res.json()["data"]["plans"]
        prices = [int(float(p["price_inr"])) for p in plans]
        self.assertEqual(prices, [0, 199, 499, 999, 2999])

        # Verify ₹199 plan has strict API cost ceiling <= ₹45
        plan_199 = next(p for p in plans if p["slug"] == "starter-199")
        self.assertLessEqual(plan_199["quotas"]["api_cost_ceiling_inr"], 45)

        # Create Razorpay order as student
        self.client.force_authenticate(user=self.student)
        ord_res = self.client.post("/api/v1/billing/razorpay/create-order/", {"plan_slug": "starter-199"}, format="json")
        self.assertEqual(ord_res.status_code, 201)
        gw_order_id = ord_res.json()["data"]["gateway_order_id"]

        # Simulate genuine HMAC-SHA256 verified Razorpay webhook
        webhook_secret = "test_rzp_webhook_secret_123"
        body_bytes = json.dumps({
            "event": "payment.captured",
            "payload": {"payment": {"entity": {"order_id": gw_order_id}}},
        }).encode("utf-8")
        sig = hmac.new(webhook_secret.encode("utf-8"), body_bytes, hashlib.sha256).hexdigest()

        with patch.dict(os.environ, {"RAZORPAY_WEBHOOK_SECRET": webhook_secret}):
            wh_res = self.client.post(
                "/api/v1/billing/razorpay/webhook/",
                data=body_bytes,
                content_type="application/json",
                HTTP_X_RAZORPAY_SIGNATURE=sig,
                HTTP_X_RAZORPAY_EVENT_ID="evt_v4_001",
            )
        self.assertEqual(wh_res.status_code, 200)

        # Verify student's subscription is now active Starter 199 (25 daily AI tickets)
        sub_res = self.client.get("/api/v1/billing/my-subscription/")
        self.assertEqual(sub_res.status_code, 200)
        sub = sub_res.json()["data"]["subscription"]
        self.assertEqual(sub["plan_slug"], "starter-199")
        self.assertTrue(sub["is_paid"])
        self.assertEqual(sub["daily_ai_tickets_limit"], 25)

    def test_persistent_bearer_token_stays_logged_in_without_cookies(self):
        # Login returns a 30-day signed auth_token
        login_res = self.client.post(
            "/api/v1/accounts/login/",
            {"email": "student_v4@studyverse.test", "password": "StrongPassword123!"},
            format="json",
        )
        self.assertEqual(login_res.status_code, 200)
        token = login_res.json()["data"]["auth_token"]
        self.assertTrue(len(token) > 20)

        # Fresh APIClient with ZERO cookies (simulating Android app idle/restart)
        fresh = APIClient()
        me_res = fresh.get("/api/v1/accounts/me/", HTTP_AUTHORIZATION=f"Bearer {token}")
        self.assertEqual(me_res.status_code, 200)
        self.assertEqual(me_res.json()["data"]["email"], "student_v4@studyverse.test")

        # Profile name update works cleanly via Bearer token without CSRF failure
        patch_res = fresh.patch(
            "/api/v1/accounts/me/",
            {"full_name": "Saheb Kumar Sahni"},
            format="json",
            HTTP_AUTHORIZATION=f"Bearer {token}",
        )
        self.assertEqual(patch_res.status_code, 200)
        self.assertEqual(patch_res.json()["data"]["full_name"], "Saheb Kumar Sahni")

    def test_free_ai_ticket_limit_triggers_upgrade_prompt(self):
        self.client.force_authenticate(user=self.student)
        conv = AIConversation.objects.create(owner=self.student, title="Test", level="beginner", language="hi")
        for i in range(5):
            AIMessage.objects.create(conversation=conv, role="user", content=f"Doubt {i}")

        # 6th doubt must be blocked with 402 UPGRADE_REQUIRED
        res = self.client.post("/api/v1/ai-teacher/ask/", {"prompt": "6th doubt"}, format="json")
        self.assertEqual(res.status_code, 402)
        self.assertEqual(res.json()["error"]["code"], "UPGRADE_REQUIRED")

    def test_phone_otp_validation_zero_repeat_otp_login_and_google_ready(self):
        # Invalid phone rejected before SMS gateway
        bad = self.client.post("/api/v1/accounts/phone/request-otp/", {"phone": "12345"}, format="json")
        self.assertEqual(bad.status_code, 400)
        self.assertEqual(bad.json()["error"]["code"], "INVALID_PHONE")

        # Valid 10-digit Indian phone respects SMS_OTP_ENABLED=false
        off = self.client.post("/api/v1/accounts/phone/request-otp/", {"phone": "9876543210"}, format="json")
        self.assertEqual(off.status_code, 503)
        self.assertEqual(off.json()["error"]["code"], "SMS_UPGRADE_READY")

        # Zero-repeat-OTP trusted device instant login succeeds with signed device token
        dev_id = "android_device_saheb_001"
        token = make_trusted_device_token("9876543210", dev_id)
        inst = self.client.post(
            "/api/v1/accounts/phone/instant-login/",
            {"phone": "9876543210", "device_id": dev_id, "trusted_device_token": token},
            format="json",
        )
        self.assertEqual(inst.status_code, 200)
        self.assertTrue(inst.json()["data"]["otp_saved"])
        self.assertTrue(bool(inst.json()["data"].get("auth_token")))

        # Google OAuth honest readiness
        g = self.client.post("/api/v1/accounts/google/", {"id_token": "dummy"}, format="json")
        self.assertEqual(g.status_code, 503)
        self.assertEqual(g.json()["error"]["code"], "GOOGLE_OAUTH_READY")

    def test_personalized_study_reminders(self):
        self.client.force_authenticate(user=self.student)
        res = self.client.get("/api/v1/notifications/study-reminders/")
        self.assertEqual(res.status_code, 200)
        rems = res.json()["data"]["reminders"]
        self.assertGreaterEqual(len(rems), 2)
        self.assertIn("Aaiye padhai kijiye", rems[0]["title"])


    def test_topper_fee_refund_guarantee_and_admin_review(self):
        from apps.billing.models import PaymentOrder, Plan
        from apps.billing.plans_catalog import ensure_default_plans

        ensure_default_plans()
        self.client.force_authenticate(user=self.student)

        # Free user cannot submit a fake refund claim
        blocked = self.client.post(
            "/api/v1/billing/fee-refund/claim/",
            {
                "exam_name": "BPSC 71st CCE",
                "exam_type": "competitive",
                "roll_number": "BPSC2026001",
                "score_or_rank": "Rank 12",
                "upi_id": "saheb@upi",
            },
            format="json",
        )
        self.assertEqual(blocked.status_code, 400)
        self.assertEqual(blocked.json()["error"]["code"], "NO_PAID_SUBSCRIPTION")

        # Simulate verified paid order (₹499)
        plan_499 = Plan.objects.get(slug="pro-499")
        PaymentOrder.objects.create(
            user=self.student,
            plan=plan_499,
            gateway_order_id="order_paid_refund_test_1",
            amount_inr=plan_499.price_inr,
            status="paid",
            backend_verified=True,
        )

        # Submit claim -> server auto-calculates ₹499.00
        claim_res = self.client.post(
            "/api/v1/billing/fee-refund/claim/",
            {
                "exam_name": "BPSC 71st CCE",
                "exam_type": "competitive",
                "roll_number": "BPSC2026001",
                "score_or_rank": "Selected — Rank 12",
                "upi_id": "saheb@upi",
                "testimonial_consent": True,
                "testimonial_quote": "STUDYVERSE AI se daily mock test dekar mera selection hua!",
            },
            format="json",
        )
        self.assertEqual(claim_res.status_code, 201)
        claim_data = claim_res.json()["data"]
        self.assertEqual(claim_data["calculated_refund_inr"], "499.00")
        claim_id = claim_data["id"]

        # Duplicate claim with same roll number blocked
        dup = self.client.post(
            "/api/v1/billing/fee-refund/claim/",
            {
                "exam_name": "BPSC 71st CCE",
                "roll_number": "BPSC2026001",
                "score_or_rank": "Rank 12",
                "upi_id": "saheb@upi",
            },
            format="json",
        )
        self.assertEqual(dup.status_code, 400)
        self.assertEqual(dup.json()["error"]["code"], "DUPLICATE_CLAIM")

        # Admin reviews and marks Paid with UTR
        admin_user = User.objects.create_user(
            email="admin_refund@studyverse.test",
            password="AdminPassword123!",
            full_name="Saheb Admin",
            is_staff=True,
        )
        self.client.force_authenticate(user=admin_user)
        rev = self.client.post(
            f"/api/v1/billing/admin/fee-refund/claims/{claim_id}/review/",
            {"status": "paid", "payout_utr": "UTR9988776655", "admin_note": "Verified on official BPSC result"},
            format="json",
        )
        self.assertEqual(rev.status_code, 200)
        self.assertEqual(rev.json()["data"]["status"], "paid")

        # Verified winner now appears in real Hall of Fame
        self.client.force_authenticate(user=self.student)
        st = self.client.get("/api/v1/billing/fee-refund/status/")
        self.assertEqual(st.status_code, 200)
        hof = st.json()["data"]["hall_of_fame"]
        self.assertEqual(len(hof), 1)
        self.assertEqual(hof[0]["refunded_inr"], "499.00")
