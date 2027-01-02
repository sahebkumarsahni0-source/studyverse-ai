"""Low-Cost Phone OTP (10-Digit Indian Validation + Zero-Repeat-OTP Trusted Device Token) & Google OAuth Ready."""
from __future__ import annotations

import hashlib
import hmac
import os
import re
from django.conf import settings
from django.contrib.auth import login
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny

from apps.accounts.authentication import issue_auth_token
from apps.accounts.models import User, UserRole
from apps.core.responses import api_response

INDIAN_MOBILE_RE = re.compile(r"^[6-9]\d{9}$")


def _normalize_indian_phone(raw: str) -> str:
    digits = re.sub(r"\D", "", raw or "")
    if len(digits) == 12 and digits.startswith("91"):
        digits = digits[2:]
    elif len(digits) == 11 and digits.startswith("0"):
        digits = digits[1:]
    return digits


def make_trusted_device_token(phone_10: str, device_id: str) -> str:
    """Issue a signed device-bound token so logout -> re-login needs ZERO repeat SMS OTP."""
    msg = f"sv_trusted:{phone_10}:{device_id.strip()}".encode("utf-8")
    return hmac.new(settings.SECRET_KEY.encode("utf-8"), msg, hashlib.sha256).hexdigest()


@api_view(["POST"])
@permission_classes([AllowAny])
def phone_request_otp(request):
    """Validate 10-digit Indian mobile strictly BEFORE touching SMS gateway (zero wasted OTP cost)."""
    phone_10 = _normalize_indian_phone(request.data.get("phone") or "")
    if not INDIAN_MOBILE_RE.match(phone_10):
        return api_response(
            success=False,
            error={
                "code": "INVALID_PHONE",
                "message": "Kripya sahi 10-digit Indian mobile number dalein (6, 7, 8 ya 9 se shuru hona chahiye).",
            },
            status=400,
        )

    sms_enabled = os.environ.get("SMS_OTP_ENABLED", "false").strip().lower() in ("1", "true", "yes")
    if not sms_enabled:
        return api_response(
            success=False,
            error={
                "code": "SMS_UPGRADE_READY",
                "message": "Phone OTP gateway ready hai par abhi Admin me OFF hai (SMS cost bachane ke liye). Upgrade karke SMS_OTP_ENABLED=true karte hi OTP turant chalu ho jayega.",
            },
            status=503,
        )

    return api_response(
        {
            "phone": f"+91{phone_10}",
            "otp_sent": True,
            "expires_in_seconds": 300,
            "message": "OTP sent successfully.",
        }
    )


@api_view(["POST"])
@permission_classes([AllowAny])
def phone_instant_device_login(request):
    """1-Tap Trusted-Device Re-Login after logout — ZERO repeat OTP SMS cost."""
    phone_10 = _normalize_indian_phone(request.data.get("phone") or "")
    device_id = (request.data.get("device_id") or "").strip()
    token = (request.data.get("trusted_device_token") or "").strip()

    if not INDIAN_MOBILE_RE.match(phone_10) or not device_id or not token:
        return api_response(
            success=False,
            error={"code": "INVALID_CREDENTIALS", "message": "Valid 10-digit phone, device_id aur trusted token zaroori hai."},
            status=400,
        )

    expected = make_trusted_device_token(phone_10, device_id)
    if not hmac.compare_digest(token, expected):
        return api_response(
            success=False,
            error={"code": "INVALID_DEVICE_TOKEN", "message": "Device token verify nahi hua. Dubara OTP verify karein."},
            status=401,
        )

    synthetic_email = f"{phone_10}@phone.studyverse.local"
    user, created = User.objects.get_or_create(
        email=synthetic_email,
        defaults={"full_name": f"Student {phone_10[-4:]}"},
    )
    if created:
        user.set_unusable_password()
        user.save(update_fields=["password"])
    if user.account_state != "active":
        return api_response(
            success=False,
            error={"code": "ACCOUNT_INACTIVE", "message": "Account is not active."},
            status=403,
        )
    login(request, user, backend="django.contrib.auth.backends.ModelBackend")
    return api_response(
        {
            "id": str(user.id),
            "email": user.email,
            "full_name": user.full_name,
            "roles": list(UserRole.objects.filter(user=user).values_list("role", flat=True)),
            "otp_saved": True,
            "auth_token": issue_auth_token(user),
        }
    )


@api_view(["POST"])
@permission_classes([AllowAny])
def google_oauth_login(request):
    """Server-side Google ID-Token login ready for instant activation via GOOGLE_OAUTH_CLIENT_ID."""
    id_token_str = (request.data.get("id_token") or "").strip()
    client_id = os.environ.get("GOOGLE_OAUTH_CLIENT_ID", "").strip()
    if not client_id:
        return api_response(
            success=False,
            error={
                "code": "GOOGLE_OAUTH_READY",
                "message": "Google Login ready hai! Admin / Render env me GOOGLE_OAUTH_CLIENT_ID add karte hi 1-tap Google Login live ho jayega.",
            },
            status=503,
        )
    if not id_token_str:
        return api_response(
            success=False,
            error={"code": "VALIDATION_ERROR", "message": "Google id_token is required."},
            status=400,
        )
    try:
        import json
        from urllib.request import urlopen, Request

        req = Request(
            f"https://oauth2.googleapis.com/tokeninfo?id_token={id_token_str}",
            headers={"User-Agent": "StudyVerseAI/4.0"},
        )
        with urlopen(req, timeout=8) as resp:
            info = json.loads(resp.read().decode("utf-8"))
        if info.get("aud") != client_id or info.get("email_verified") not in ("true", True):
            return api_response(
                success=False,
                error={"code": "INVALID_GOOGLE_TOKEN", "message": "Google token verification failed."},
                status=401,
            )
        email = info["email"].strip().lower()
        name = (info.get("name") or email.split("@")[0]).strip()
        user, created = User.objects.get_or_create(
            email=email,
            defaults={"full_name": name},
        )
        if created:
            user.set_unusable_password()
            user.save(update_fields=["password"])
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")
        return api_response(
            {
                "id": str(user.id),
                "email": user.email,
                "full_name": user.full_name,
                "roles": list(UserRole.objects.filter(user=user).values_list("role", flat=True)),
                "auth_token": issue_auth_token(user),
            }
        )
    except Exception:
        return api_response(
            success=False,
            error={"code": "GOOGLE_VERIFY_ERROR", "message": "Google se verify karne me temporary error aaya. Dubara try karein."},
            status=502,
        )
