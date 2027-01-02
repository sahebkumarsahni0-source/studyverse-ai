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


def _otp_digest(phone_10: str, otp_code: str) -> str:
    msg = f"sv_otp_v1:{phone_10}:{otp_code.strip()}".encode("utf-8")
    return hmac.new(settings.SECRET_KEY.encode("utf-8"), msg, hashlib.sha256).hexdigest()


@api_view(["POST"])
@permission_classes([AllowAny])
def phone_request_otp(request):
    """Validate 10-digit Indian mobile and deliver 6-digit OTP via APITxT (/api/sendOTP)."""
    import json
    import secrets
    from urllib.error import HTTPError
    from urllib.parse import urlencode
    from urllib.request import Request, urlopen
    from django.core.signing import TimestampSigner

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

    apitxt_key = (os.environ.get("APITXT_API_KEY") or os.environ.get("APITXT_KEY") or "").strip()
    sms_flag = os.environ.get("SMS_OTP_ENABLED", "").strip().lower()
    sms_enabled = (sms_flag in ("1", "true", "yes")) or (bool(apitxt_key) and sms_flag != "false")
    if not sms_enabled or not apitxt_key:
        return api_response(
            success=False,
            error={
                "code": "SMS_UPGRADE_READY",
                "message": "Phone OTP chalu karne ke liye Render Environment me APITXT_API_KEY aur SMS_OTP_ENABLED=true add karein.",
            },
            status=503,
        )

    otp_code = f"{secrets.randbelow(900000) + 100000}"
    form_fields = {
        "authkey": apitxt_key,
        "mobile": f"91{phone_10}",
        "otp": otp_code,
    }
    channel = os.environ.get("APITXT_CHANNEL", "").strip().lower()
    if channel in ("sms", "whatsapp", "voice"):
        form_fields["channel"] = channel
    template_id = os.environ.get("APITXT_TEMPLATE_ID", "").strip()
    if template_id:
        form_fields["template_id"] = template_id

    try:
        req = Request(
            "https://apitxt.com/api/sendOTP",
            data=urlencode(form_fields).encode("utf-8"),
            headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
                "User-Agent": "StudyVerseAI/4.0",
            },
        )
        with urlopen(req, timeout=12) as resp:
            raw_body = resp.read().decode("utf-8", errors="replace")
            try:
                gw_json = json.loads(raw_body)
            except Exception:
                gw_json = {"raw": raw_body}
        status_str = str(gw_json.get("status") or "").strip().lower()
        if status_str in ("error", "failed", "false"):
            return api_response(
                success=False,
                error={
                    "code": "OTP_GATEWAY_REJECTED",
                    "message": str(gw_json.get("message") or "APITxT OTP send failed. API key ya credits check karein."),
                },
                status=502,
            )
    except HTTPError as exc:
        err_msg = f"APITxT gateway error ({exc.code}). API key ya credits check karein."
        return api_response(success=False, error={"code": "OTP_GATEWAY_HTTP_ERROR", "message": err_msg}, status=502)
    except Exception:
        return api_response(
            success=False,
            error={"code": "OTP_GATEWAY_ERROR", "message": "OTP gateway se connect nahi ho paya. 10 second baad dubara try karein."},
            status=502,
        )

    signer = TimestampSigner(salt="studyverse-phone-otp")
    otp_session_token = signer.sign(f"{phone_10}:{_otp_digest(phone_10, otp_code)}")
    req_id = ""
    if isinstance(gw_json.get("data"), dict):
        req_id = str(gw_json["data"].get("request_id") or "")

    return api_response(
        {
            "phone": f"+91{phone_10}",
            "otp_sent": True,
            "expires_in_seconds": 300,
            "otp_session_token": otp_session_token,
            "request_id": req_id,
            "message": "6-digit OTP aapke mobile number par bhej diya gaya hai!",
        }
    )


@api_view(["POST"])
@permission_classes([AllowAny])
def phone_verify_otp(request):
    """Verify 6-digit OTP server-side (zero extra gateway cost) and issue auth_token + trusted_device_token."""
    from django.core.signing import BadSignature, SignatureExpired, TimestampSigner

    phone_10 = _normalize_indian_phone(request.data.get("phone") or "")
    otp_code = re.sub(r"\D", "", str(request.data.get("otp") or ""))
    otp_session_token = (request.data.get("otp_session_token") or "").strip()
    device_id = (request.data.get("device_id") or "android-default").strip()[:120]

    if not INDIAN_MOBILE_RE.match(phone_10) or len(otp_code) < 4 or not otp_session_token:
        return api_response(
            success=False,
            error={"code": "VALIDATION_ERROR", "message": "Sahi mobile number aur 6-digit OTP dalein."},
            status=400,
        )

    signer = TimestampSigner(salt="studyverse-phone-otp")
    try:
        unsigned = signer.unsign(otp_session_token, max_age=300)
    except SignatureExpired:
        return api_response(
            success=False,
            error={"code": "OTP_EXPIRED", "message": "OTP expire ho gaya hai (5 min limit). Naya OTP mangwayein."},
            status=400,
        )
    except BadSignature:
        return api_response(
            success=False,
            error={"code": "INVALID_OTP_SESSION", "message": "OTP session invalid hai. Dubara Send OTP dabayein."},
            status=400,
        )

    parts = unsigned.split(":", 1)
    if len(parts) != 2 or parts[0] != phone_10:
        return api_response(
            success=False,
            error={"code": "PHONE_MISMATCH", "message": "Mobile number OTP session se match nahi kar raha."},
            status=400,
        )

    expected_digest = parts[1]
    if not hmac.compare_digest(_otp_digest(phone_10, otp_code), expected_digest):
        return api_response(
            success=False,
            error={"code": "WRONG_OTP", "message": "Galat OTP dala hai. SMS check karke sahi 6-digit code dalein."},
            status=401,
        )

    synthetic_email = f"{phone_10}@phone.studyverse.local"
    user, created = User.objects.get_or_create(
        email=synthetic_email,
        defaults={"full_name": f"Student {phone_10[-4:]}"},
    )
    if created:
        user.set_unusable_password()
        if hasattr(user, "phone"):
            user.phone = phone_10
        user.save()
        UserRole.objects.get_or_create(user=user, role="STUDENT")
    elif hasattr(user, "phone") and not user.phone:
        user.phone = phone_10
        user.save(update_fields=["phone"])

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
            "phone": phone_10,
            "roles": list(UserRole.objects.filter(user=user).values_list("role", flat=True)),
            "auth_token": issue_auth_token(user),
            "trusted_device_token": make_trusted_device_token(phone_10, device_id),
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
        allowed_ids = [c.strip() for c in client_id.split(",") if c.strip()]
        if info.get("aud") not in allowed_ids or info.get("email_verified") not in ("true", True):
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


@api_view(["GET"])
@permission_classes([AllowAny])
def google_oauth_config(_request):
    """Returns whether Google Sign-In is active and the primary public Web Client ID."""
    raw = os.environ.get("GOOGLE_OAUTH_CLIENT_ID", "").strip()
    ids = [c.strip() for c in raw.split(",") if c.strip()]
    has_secret = bool(os.environ.get("GOOGLE_OAUTH_CLIENT_SECRET", "").strip())
    return api_response({"enabled": bool(ids), "browser_oauth_ready": bool(ids and has_secret), "client_id": ids[0] if ids else ""})


def _google_primary_client_id() -> str:
    raw = os.environ.get("GOOGLE_OAUTH_CLIENT_ID", "").strip()
    ids = [c.strip() for c in raw.split(",") if c.strip()]
    return ids[0] if ids else ""


@api_view(["GET"])
@permission_classes([AllowAny])
def google_oauth_start(request):
    """Starts real Google OAuth 2.0 browser flow for Android App (deep link) or Web."""
    from urllib.parse import urlencode
    from django.http import HttpResponse, HttpResponseRedirect

    client_id = _google_primary_client_id()
    client_secret = os.environ.get("GOOGLE_OAUTH_CLIENT_SECRET", "").strip()
    source = (request.GET.get("source") or "app").strip().lower()
    if not client_id or not client_secret:
        html = (
            "<html><body style='font-family:sans-serif;padding:28px;text-align:center;'>"
            "<h2>Google Login Setup Pending</h2>"
            "<p>Render Environment Variables me <b>GOOGLE_OAUTH_CLIENT_ID</b> aur "
            "<b>GOOGLE_OAUTH_CLIENT_SECRET</b> add karte hi 1-Tap Google Login live ho jayega.</p>"
            "</body></html>"
        )
        return HttpResponse(html, status=503)

    redirect_uri = request.build_absolute_uri("/api/v1/accounts/google/callback/")
    if redirect_uri.startswith("http://") and "localhost" not in redirect_uri and "127.0.0.1" not in redirect_uri:
        redirect_uri = "https://" + redirect_uri[len("http://"):]

    state_sig = hmac.new(
        settings.SECRET_KEY.encode("utf-8"),
        f"sv_google:{source}".encode("utf-8"),
        hashlib.sha256,
    ).hexdigest()[:24]
    params = urlencode(
        {
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": "openid email profile",
            "access_type": "online",
            "prompt": "select_account",
            "state": f"{source}:{state_sig}",
        }
    )
    return HttpResponseRedirect(f"https://accounts.google.com/o/oauth2/v2/auth?{params}")


@api_view(["GET"])
@permission_classes([AllowAny])
def google_oauth_callback(request):
    """Handles Google OAuth 2.0 callback and returns signed auth_token to Android App via studyverseai://auth."""
    import json
    from urllib.parse import urlencode
    from urllib.request import Request, urlopen
    from django.http import HttpResponse, HttpResponseRedirect

    code = (request.GET.get("code") or "").strip()
    state = (request.GET.get("state") or "app:").strip()
    source = state.split(":", 1)[0] or "app"
    client_id = _google_primary_client_id()
    client_secret = os.environ.get("GOOGLE_OAUTH_CLIENT_SECRET", "").strip()

    if not code or not client_id or not client_secret:
        return HttpResponse("Google sign-in cancelled or not configured.", status=400)

    redirect_uri = request.build_absolute_uri("/api/v1/accounts/google/callback/")
    if redirect_uri.startswith("http://") and "localhost" not in redirect_uri and "127.0.0.1" not in redirect_uri:
        redirect_uri = "https://" + redirect_uri[len("http://"):]

    try:
        token_body = urlencode(
            {
                "code": code,
                "client_id": client_id,
                "client_secret": client_secret,
                "redirect_uri": redirect_uri,
                "grant_type": "authorization_code",
            }
        ).encode("utf-8")
        token_req = Request(
            "https://oauth2.googleapis.com/token",
            data=token_body,
            headers={"Content-Type": "application/x-www-form-urlencoded", "User-Agent": "StudyVerseAI/4.0"},
        )
        with urlopen(token_req, timeout=10) as resp:
            tok_data = json.loads(resp.read().decode("utf-8"))

        access_token = tok_data.get("access_token") or ""
        if not access_token:
            return HttpResponse("Google token exchange failed.", status=401)

        info_req = Request(
            "https://www.googleapis.com/oauth2/v3/userinfo",
            headers={"Authorization": f"Bearer {access_token}", "User-Agent": "StudyVerseAI/4.0"},
        )
        with urlopen(info_req, timeout=10) as resp:
            info = json.loads(resp.read().decode("utf-8"))

        email = (info.get("email") or "").strip().lower()
        if not email:
            return HttpResponse("Google account email not verified.", status=401)
        name = (info.get("name") or email.split("@")[0]).strip()
        user, created = User.objects.get_or_create(email=email, defaults={"full_name": name})
        if created:
            user.set_unusable_password()
            user.save(update_fields=["password"])
            UserRole.objects.get_or_create(user=user, role="STUDENT")
        login(request, user, backend="django.contrib.auth.backends.ModelBackend")
        auth_token = issue_auth_token(user)

        if source == "web":
            web_origin = os.environ.get("WEB_APP_ORIGIN", "https://studyverse-ai-six.vercel.app").rstrip("/")
            return HttpResponseRedirect(f"{web_origin}/?google_token={auth_token}")

        deep_link = f"studyverseai://auth?token={auth_token}"
        html = (
            f"<html><head><meta http-equiv='refresh' content='0;url={deep_link}' /></head>"
            f"<body style='font-family:sans-serif;padding:28px;text-align:center;'>"
            f"<h2>Login Successful!</h2>"
            f"<p>STUDYVERSE AI App wapas khul raha hai...</p>"
            f"<p><a href='{deep_link}' style='display:inline-block;padding:12px 20px;background:#7C3AED;color:#fff;border-radius:10px;text-decoration:none;font-weight:bold;'>Open STUDYVERSE AI App</a></p>"
            f"<script>window.location.href='{deep_link}';</script>"
            f"</body></html>"
        )
        return HttpResponse(html)
    except Exception:
        return HttpResponse("Google login temporary error. Kripya dubara try karein.", status=502)
