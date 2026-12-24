"""SMS/OTP, Email (SMTP), Auth (OAuth/Firebase), Payments (Razorpay), Storage (S3), Video (FFmpeg) & FCM Adapters."""
from __future__ import annotations

import hashlib
import hmac
import secrets as py_secrets
import shutil
import time
from urllib.parse import urlencode

from .base import BaseProviderAdapter, ProviderResponse


class IndiaSMSOTPAdapter(BaseProviderAdapter):
    provider_slug = "india-sms-otp"
    provider_name = "India DLT SMS & OTP Adapter"
    category_slug = "sms_otp"
    required_secrets = ("api_key",)
    allows_auto_fallback = False
    config_schema = {"sender_id": "", "dlt_template_id": "", "otp_ttl_seconds": 300, "max_attempts": 3}

    @staticmethod
    def generate_otp(length: int = 6) -> tuple[str, str]:
        code = "".join(str(py_secrets.randbelow(10)) for _ in range(length))
        digest = hashlib.sha256(code.encode("utf-8")).hexdigest()
        return code, digest

    @staticmethod
    def verify_otp(code: str, expected_sha256: str, *, issued_at_ts: float, ttl_seconds: int = 300, attempts_used: int = 0, max_attempts: int = 3) -> tuple[bool, str]:
        if attempts_used >= max_attempts:
            return False, "OTP_MAX_ATTEMPTS_EXCEEDED"
        if time.time() - issued_at_ts > ttl_seconds:
            return False, "OTP_EXPIRED"
        got = hashlib.sha256((code or "").encode("utf-8")).hexdigest()
        if not hmac.compare_digest(got, expected_sha256):
            return False, "OTP_INVALID"
        return True, "OK"


class SMTPEmailAdapter(BaseProviderAdapter):
    provider_slug = "smtp-email"
    provider_name = "SMTP / Transactional Email Adapter"
    category_slug = "email"
    required_secrets = ("smtp_password",)
    config_schema = {"host": "", "port": 587, "username": "", "use_tls": True, "from_email": ""}

    def validate_config(self) -> tuple[bool, str]:
        ok, msg = self.validate_credentials()
        if not ok:
            return ok, msg
        if not self.config.get("host") or not self.config.get("from_email"):
            return False, "SMTP host and from_email are required."
        return True, "ok"


class GoogleOAuthAdapter(BaseProviderAdapter):
    provider_slug = "google-oauth"
    provider_name = "Google OAuth2 / OIDC Adapter"
    category_slug = "google_oauth"
    required_secrets = ("client_secret",)
    allows_auto_fallback = False
    config_schema = {"client_id": "", "redirect_uri": ""}

    def build_authorization_url(self, state: str, scope: str = "openid email profile") -> str:
        params = urlencode({
            "client_id": self.config.get("client_id", ""),
            "redirect_uri": self.config.get("redirect_uri", ""),
            "response_type": "code",
            "scope": scope,
            "state": state,
        })
        return f"https://accounts.google.com/o/oauth2/v2/auth?{params}"


class FirebaseAuthAdapter(BaseProviderAdapter):
    provider_slug = "firebase-auth"
    provider_name = "Firebase Authentication Adapter"
    category_slug = "google_oauth"
    required_secrets = ("service_account_json",)
    allows_auto_fallback = False
    config_schema = {"project_id": ""}

    def validate_token_claims(self, claims: dict) -> tuple[bool, str]:
        project_id = self.config.get("project_id", "")
        if not project_id:
            return False, "MISSING_PROJECT_ID"
        if claims.get("aud") != project_id:
            return False, "AUDIENCE_MISMATCH"
        if claims.get("iss") != f"https://securetoken.google.com/{project_id}":
            return False, "ISSUER_MISMATCH"
        if int(claims.get("exp", 0)) <= int(time.time()):
            return False, "TOKEN_EXPIRED"
        return True, "ok"


class RazorpayPaymentAdapter(BaseProviderAdapter):
    provider_slug = "razorpay"
    provider_name = "Razorpay Payment Gateway"
    category_slug = "payment_gateway"
    required_secrets = ("key_secret", "webhook_secret")
    allows_auto_fallback = False
    config_schema = {"key_id": "", "base_url": "https://api.razorpay.com/v1"}

    def verify_payment_signature(self, order_id: str, payment_id: str, signature: str) -> bool:
        secret = self.secrets.get("key_secret", "")
        if not secret or not order_id or not payment_id or not signature:
            return False
        msg = f"{order_id}|{payment_id}".encode("utf-8")
        expected = hmac.new(secret.encode("utf-8"), msg, hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, signature)

    def verify_webhook_signature(self, raw_body: bytes, signature: str) -> bool:
        secret = self.secrets.get("webhook_secret", "")
        if not secret or not raw_body or not signature:
            return False
        expected = hmac.new(secret.encode("utf-8"), raw_body, hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, signature)


class S3StorageAdapter(BaseProviderAdapter):
    provider_slug = "s3-storage"
    provider_name = "S3-Compatible Private Object Storage"
    category_slug = "cloud_storage"
    required_secrets = ("access_key_id", "secret_access_key")
    allows_auto_fallback = False
    config_schema = {"bucket": "", "region": "ap-south-1", "endpoint_url": "", "force_private": True}

    def validate_object_key(self, object_key: str, *, acl: str = "private") -> tuple[bool, str]:
        if acl != "private":
            return False, "PUBLIC_ACL_FORBIDDEN"
        if not object_key or ".." in object_key or object_key.startswith("/"):
            return False, "INVALID_OBJECT_KEY"
        return True, "ok"


class FFmpegVideoAdapter(BaseProviderAdapter):
    provider_slug = "ffmpeg-video"
    provider_name = "FFmpeg Video Processing Service"
    category_slug = "video_streaming"
    required_secrets = ()

    def test_connection(self) -> ProviderResponse:
        path = shutil.which("ffmpeg")
        if not path:
            return ProviderResponse(
                ok=False,
                provider_slug=self.provider_slug,
                category_slug=self.category_slug,
                error_code="BINARY_NOT_INSTALLED",
                error_message="Local `ffmpeg` binary is not installed on this host.",
            )
        return ProviderResponse(
            ok=True,
            provider_slug=self.provider_slug,
            category_slug=self.category_slug,
            data={"binary_path": path},
        )

    @staticmethod
    def build_transcode_args(input_path: str, output_path: str) -> list[str]:
        return ["ffmpeg", "-y", "-i", input_path, "-c:v", "libx264", "-preset", "fast", "-c:a", "aac", output_path]


class FCMNotificationAdapter(BaseProviderAdapter):
    provider_slug = "fcm-push"
    provider_name = "Firebase Cloud Messaging (FCM)"
    category_slug = "firebase_push"
    required_secrets = ("service_account_json",)
    config_schema = {"project_id": ""}

    def build_message_payload(self, device_token: str, title: str, body: str) -> dict:
        if not (device_token or "").strip():
            raise ValueError("device_token is required.")
        return {
            "message": {
                "token": device_token,
                "notification": {"title": title[:120], "body": body[:500]},
            }
        }
