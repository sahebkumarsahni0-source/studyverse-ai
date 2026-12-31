"""Automated verification tests for STUDYVERSE AI V4 Enterprise Upgrade:
- All 11 Profit-Protected Plans (₹0 to ₹1999) + Razorpay HMAC-SHA256 webhook activation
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

    def test_all_11_profit_protected_plans_and_razorpay_webhook_activation(self):
        res = self.client.get("/api/v1/billing/plans/")
        self.assertEqual(res.status_code, 200)
        plans = res.json()["data"]["plans"]
        prices = [int(float(p["price_inr"])) for p in plans]
        self.assertEqual(prices, [0, 99, 299, 399, 499, 699, 799, 999, 1599, 1799, 1999, 2999])

        # Verify ₹99 plan has strict API cost ceiling <= ₹25 (protecting ₹60+ margin)
        plan_99 = next(p for p in plans if p["slug"] == "starter-99")
        self.assertLessEqual(plan_99["quotas"]["api_cost_ceiling_inr"], 25)

        # Create Razorpay order as student
        self.client.force_authenticate(user=self.student)
        ord_res = self.client.post("/api/v1/billing/razorpay/create-order/", {"plan_slug": "starter-99"}, format="json")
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

        # Verify student's subscription is now active Starter 99 (15 daily AI tickets)
        sub_res = self.client.get("/api/v1/billing/my-subscription/")
        self.assertEqual(sub_res.status_code, 200)
        sub = sub_res.json()["data"]["subscription"]
        self.assertEqual(sub["plan_slug"], "starter-99")
        self.assertTrue(sub["is_paid"])
        self.assertEqual(sub["daily_ai_tickets_limit"], 15)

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
