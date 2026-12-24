"""Integration & regression tests for Phases 2, 3 & Addendum A."""
from __future__ import annotations

from cryptography.fernet import Fernet
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from apps.accounts.models import CanonicalRole, RolePermission, User, UserRole
from apps.localization.models import Language
from apps.security.crypto import SecretEncryptionError, decrypt_secret, encrypt_secret
from apps.security.models import AuditLog
from .models import (
    IntegrationAuditLog,
    IntegrationCategory,
    IntegrationConfiguration,
    IntegrationEnvironment,
    IntegrationModuleMapping,
    IntegrationProvider,
)


TEST_MASTER_KEY = Fernet.generate_key().decode("utf-8")


@override_settings(INTEGRATION_MASTER_KEY=TEST_MASTER_KEY)
class StudyverseFoundationIntegrationTests(TestCase):
    def setUp(self) -> None:
        self.client = APIClient()
        self.student = User.objects.create_user(email="student@example.com", password="StrongPassword123!")
        UserRole.objects.create(user=self.student, role=CanonicalRole.STUDENT)

        self.admin = User.objects.create_superuser(email="admin@example.com", password="AdminPassword123!")

        self.env_dev = IntegrationEnvironment.objects.create(name="development")
        self.cat_payment = IntegrationCategory.objects.create(
            slug="payment", name="Payment Gateway", allows_auto_fallback=False, is_non_idempotent=True
        )
        self.cat_ai = IntegrationCategory.objects.create(
            slug="ai_model", name="AI Model API", allows_auto_fallback=True, is_non_idempotent=False
        )
        self.prov_razorpay = IntegrationProvider.objects.create(
            category=self.cat_payment, slug="razorpay", name="Razorpay", adapter_implemented=False
        )
        self.prov_ai = IntegrationProvider.objects.create(
            category=self.cat_ai, slug="mock_llm", name="Mock LLM", adapter_implemented=True
        )
        self.cfg_payment = IntegrationConfiguration.objects.create(
            name="Primary Razorpay",
            provider=self.prov_razorpay,
            environment=self.env_dev,
            is_primary=True,
            is_enabled=True,
        )
        IntegrationModuleMapping.objects.create(
            configuration=self.cfg_payment, module_name="billing", capability="checkout", is_critical=True
        )

    def test_health_endpoint(self) -> None:
        res = self.client.get("/health/")
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["database"], True)

    def test_localization_languages_endpoint(self) -> None:
        Language.objects.create(code="hi", name="Hindi", native_name="हिन्दी", is_active=True, support_tier="p0")
        Language.objects.create(code="bn", name="Bengali", native_name="বাংলা", is_active=False, support_tier="ready")
        res = self.client.get("/api/v1/localization/languages/")
        self.assertEqual(res.status_code, 200)
        codes = [x["code"] for x in res.json()["data"]["languages"]]
        self.assertEqual(codes, ["hi"])

    def test_register_login_me_logout_flow(self) -> None:
        reg = self.client.post(
            "/api/v1/accounts/register/",
            {"email": "new@example.com", "password": "SafePassword123!", "full_name": "Test Student"},
            format="json",
        )
        self.assertEqual(reg.status_code, 201)
        self.assertIn("student", reg.json()["data"]["roles"])

        login = self.client.post(
            "/api/v1/accounts/login/",
            {"email": "new@example.com", "password": "SafePassword123!"},
            format="json",
        )
        self.assertEqual(login.status_code, 200)
        me = self.client.get("/api/v1/accounts/me/")
        self.assertEqual(me.status_code, 200)
        self.assertEqual(me.json()["data"]["email"], "new@example.com")
        out = self.client.post("/api/v1/accounts/logout/")
        self.assertEqual(out.status_code, 200)

    def test_student_denied_integration_manager(self) -> None:
        self.client.force_authenticate(user=self.student)
        res = self.client.get("/api/v1/integrations/")
        self.assertEqual(res.status_code, 403)

    def test_rbac_granular_permission_allows_view_only(self) -> None:
        viewer = User.objects.create_user(email="viewer@example.com", password="ViewerPassword123!")
        UserRole.objects.create(user=viewer, role=CanonicalRole.ANALYTICS_VIEWER)
        RolePermission.objects.create(role=CanonicalRole.ANALYTICS_VIEWER, permission_code="integrations.view")
        self.client.force_authenticate(user=viewer)
        self.assertEqual(self.client.get("/api/v1/integrations/").status_code, 200)
        self.assertEqual(
            self.client.post(f"/api/v1/integrations/{self.cfg_payment.id}/secrets/", {"field_name": "api_key", "value": "secret1234"}, format="json").status_code,
            403,
        )

    def test_secret_encryption_and_masking_never_exposes_plaintext(self) -> None:
        self.client.force_authenticate(user=self.admin)
        secret_value = "test_dummy_api_key_value_9876"
        res = self.client.post(
            f"/api/v1/integrations/{self.cfg_payment.id}/secrets/",
            {"field_name": "api_key", "value": secret_value},
            format="json",
        )
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.json()["data"]["masked_display"], "••••••••9876")
        self.assertNotIn(secret_value, str(res.json()))

        listing = self.client.get("/api/v1/integrations/")
        self.assertNotIn(secret_value, str(listing.json()))

        secret_row = self.cfg_payment.secrets.get(field_name="api_key", is_active=True)
        self.assertNotEqual(secret_row.encrypted_value, secret_value)
        self.assertEqual(decrypt_secret(secret_row.encrypted_value), secret_value)

    @override_settings(INTEGRATION_MASTER_KEY="")
    def test_encryption_fails_closed_without_master_key(self) -> None:
        with self.assertRaises(SecretEncryptionError):
            encrypt_secret("sample")

    def test_non_idempotent_payment_blocks_auto_fallback(self) -> None:
        self.client.force_authenticate(user=self.admin)
        res = self.client.post(
            f"/api/v1/integrations/{self.cfg_payment.id}/fallback/",
            {"fallback_mode": "automatic"},
            format="json",
        )
        self.assertEqual(res.status_code, 400)
        self.assertEqual(res.json()["error"]["code"], "FALLBACK_BLOCKED")

    def test_safe_delete_blocks_active_primary_with_critical_dependency(self) -> None:
        self.client.force_authenticate(user=self.admin)
        res = self.client.delete(f"/api/v1/integrations/{self.cfg_payment.id}/")
        self.assertEqual(res.status_code, 409)
        self.assertEqual(res.json()["error"]["code"], "DELETE_BLOCKED")

    def test_emergency_disable_and_append_only_audit(self) -> None:
        self.client.force_authenticate(user=self.admin)
        res = self.client.post(
            f"/api/v1/integrations/{self.cfg_payment.id}/emergency-disable/",
            {"reason": "suspected key leak"},
            format="json",
        )
        self.assertEqual(res.status_code, 200)
        self.cfg_payment.refresh_from_db()
        self.assertFalse(self.cfg_payment.is_enabled)
        self.assertTrue(self.cfg_payment.is_quarantined)

        log = IntegrationAuditLog.objects.first()
        with self.assertRaises(ValueError):
            log.action = "tampered"
            log.save()
        with self.assertRaises(ValueError):
            log.delete()

        sec_log = AuditLog.objects.create(action="test_action", target_module="security")
        with self.assertRaises(ValueError):
            sec_log.delete()
