from django.test import TestCase
from rest_framework.test import APIClient

from apps.accounts.models import AccountState, User


class AccountStateAuthenticationTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(email="state-user@example.test", password="SecurePass123!")

    def test_suspended_account_cannot_sign_in(self):
        self.user.account_state = AccountState.SUSPENDED
        self.user.is_active = False
        self.user.save(update_fields=["account_state", "is_active", "updated_at"])
        response = self.client.post("/api/v1/accounts/login/", {"email": self.user.email, "password": "SecurePass123!"}, format="json")
        self.assertEqual(response.status_code, 401)

    def test_active_account_can_sign_in(self):
        response = self.client.post("/api/v1/accounts/login/", {"email": self.user.email, "password": "SecurePass123!"}, format="json")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.data["success"])
