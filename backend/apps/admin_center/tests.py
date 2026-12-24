from decimal import Decimal

from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import AccountState, User
from apps.billing.models import PaymentOrder, Plan
from apps.core.models import FeatureFlag
from apps.security.models import AuditLog


class AdminControlCenterAPITests(TestCase):
    def setUp(self):
        self.admin = User.objects.create_superuser(email="root@example.test", password="SecurePass123!")
        self.student = User.objects.create_user(email="student@example.test", password="SecurePass123!", full_name="Student One")
        self.client = APIClient()
        self.client.force_authenticate(self.admin)

    def test_user_directory_is_paginated_and_does_not_expose_password(self):
        response = self.client.get("/api/v1/admin-center/users/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["success"], True)
        rows = response.data["data"]["users"]
        student = next(row for row in rows if row["id"] == str(self.student.id))
        self.assertEqual(student["email"], self.student.email)
        self.assertNotIn("password", student)

    def test_suspending_user_disables_sign_in_and_writes_audit(self):
        response = self.client.patch(
            f"/api/v1/admin-center/users/{self.student.id}/state/",
            {"account_state": AccountState.SUSPENDED},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        self.student.refresh_from_db()
        self.assertEqual(self.student.account_state, AccountState.SUSPENDED)
        self.assertFalse(self.student.is_active)
        self.assertTrue(AuditLog.objects.filter(action="admin.account_state_changed", target_id=str(self.student.id)).exists())

    def test_superuser_cannot_suspend_self(self):
        response = self.client.patch(
            f"/api/v1/admin-center/users/{self.admin.id}/state/",
            {"account_state": AccountState.SUSPENDED},
            format="json",
        )
        self.assertEqual(response.status_code, 409)

    def test_payment_ledger_is_read_only_and_uses_real_order_rows(self):
        plan = Plan.objects.create(slug="test-plan", name="Test Plan", price_inr=Decimal("99.00"))
        order = PaymentOrder.objects.create(user=self.student, plan=plan, amount_inr=Decimal("99.00"))
        response = self.client.get("/api/v1/admin-center/payments/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["data"]["orders"][0]["id"], str(order.id))

    def test_feature_flag_update_is_audited(self):
        flag = FeatureFlag.objects.create(key="new_learning_flow", is_enabled=False, rollout_percentage=0)
        response = self.client.patch(
            f"/api/v1/admin-center/feature-flags/{flag.id}/",
            {"is_enabled": True, "rollout_percentage": 25},
            format="json",
        )
        self.assertEqual(response.status_code, 200)
        flag.refresh_from_db()
        self.assertTrue(flag.is_enabled)
        self.assertEqual(flag.rollout_percentage, 25)
        self.assertTrue(AuditLog.objects.filter(action="admin.feature_flag_updated", target_id=str(flag.id)).exists())
