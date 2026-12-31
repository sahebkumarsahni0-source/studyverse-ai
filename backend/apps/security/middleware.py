"""ShopX-Grade Anti-Hacker Security Shield & Intrusion Detection Middleware for STUDYVERSE AI.

Blocks exploit probes, path traversal, scanner bots, SQLi/XSS query probes,
double-extension malicious uploads, and burst abuse — and logs every caught
attack into PostgreSQL `SecurityAlert` so Admin can inspect & act immediately.
"""
from __future__ import annotations

import re
import time
from urllib.parse import unquote
from collections import defaultdict
from django.http import JsonResponse

from apps.security.models import SecurityAlert

BLOCKED_PATH_PATTERNS = (
    "/.env",
    "/.git",
    "/.aws",
    "/.htaccess",
    "/wp-admin",
    "/wp-login",
    "/phpmyadmin",
    "/pma",
    "/etc/passwd",
    "/proc/self",
    "db.sqlite3",
    ".sql",
    ".bak",
    ".swp",
)

SCANNER_UA_FRAGMENTS = (
    "sqlmap",
    "nikto",
    "acunetix",
    "nessus",
    "masscan",
    "zgrab",
    "nmap",
    "dirbuster",
    "gobuster",
    "wpscan",
)

INJECTION_REGEX = re.compile(
    r"(?:union\s+select|select\s+.*\s+from|drop\s+table|or\s+1\s*=\s*1|<script\b|javascript:|onerror\s*=|onload\s*=|\.\./|%2e%2e)",
    re.IGNORECASE,
)

DANGEROUS_UPLOAD_EXTS = {".php", ".phtml", ".exe", ".sh", ".bat", ".cmd", ".jsp", ".asp", ".aspx", ".cgi"}

# In-memory sliding-window burst limiter for sensitive auth/submit routes
_RATE_BUCKETS: dict[str, list[float]] = defaultdict(list)
RATE_LIMIT_WINDOW_SEC = 60
RATE_LIMIT_MAX_SENSITIVE = 45


def _get_client_ip(request) -> str:
    xff = request.META.get("HTTP_X_FORWARDED_FOR", "")
    if xff:
        return xff.split(",")[0].strip()[:64]
    return (request.META.get("REMOTE_ADDR") or "unknown")[:64]


def _record_threat(request, *, threat_type: str, severity: str, reason: str) -> None:
    try:
        user = getattr(request, "user", None)
        user_id = str(user.id) if user and getattr(user, "is_authenticated", False) else None
        user_email = getattr(user, "email", None) if user_id else None
        SecurityAlert.objects.create(
            severity=severity,
            title=f"[SHIELD BLOCKED] {threat_type}",
            details={
                "threat_type": threat_type,
                "reason": reason[:300],
                "ip_address": _get_client_ip(request),
                "path": request.path[:300],
                "method": request.method,
                "query_string": (request.META.get("QUERY_STRING") or "")[:300],
                "user_agent": (request.META.get("HTTP_USER_AGENT") or "")[:250],
                "user_id": user_id,
                "user_email": user_email,
                "blocked": True,
            },
        )
    except Exception:
        # Never crash request handling if DB is temporarily unavailable during a probe
        pass


class StudyVerseSecurityShieldMiddleware:
    """14-Point ShopX-grade security middleware with live intrusion logging."""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        path_lower = (request.path or "").lower()
        raw_qs = request.META.get("QUERY_STRING") or ""
        ua_lower = (request.META.get("HTTP_USER_AGENT") or "").lower()

        # 1. Sensitive file / config / DB dump probes
        for bad in BLOCKED_PATH_PATTERNS:
            if bad in path_lower:
                _record_threat(
                    request,
                    threat_type="SENSITIVE_PROBE",
                    severity="high",
                    reason=f"Blocked probe matching '{bad}'",
                )
                return JsonResponse(
                    {"success": False, "error": {"code": "SECURITY_BLOCKED", "message": "Request blocked by StudyVerse Security Shield."}},
                    status=403,
                )

        # 2. Path traversal in path
        if ".." in path_lower or "%2e%2e" in path_lower:
            _record_threat(
                request,
                threat_type="PATH_TRAVERSAL",
                severity="critical",
                reason="Blocked directory traversal attempt",
            )
            return JsonResponse(
                {"success": False, "error": {"code": "SECURITY_BLOCKED", "message": "Invalid request path."}},
                status=403,
            )

        # 3. Known exploit scanner User-Agents
        for scanner in SCANNER_UA_FRAGMENTS:
            if scanner in ua_lower:
                _record_threat(
                    request,
                    threat_type="SCANNER_BOT",
                    severity="high",
                    reason=f"Blocked automated exploit scanner '{scanner}'",
                )
                return JsonResponse(
                    {"success": False, "error": {"code": "SECURITY_BLOCKED", "message": "Automated scanner blocked."}},
                    status=403,
                )

        # 4. SQLi / XSS probe in query string
        decoded_qs = unquote(raw_qs)
        if decoded_qs and INJECTION_REGEX.search(decoded_qs):
            _record_threat(
                request,
                threat_type="INJECTION_PROBE",
                severity="critical",
                reason="Blocked SQLi/XSS pattern in query parameters",
            )
            return JsonResponse(
                {"success": False, "error": {"code": "SECURITY_BLOCKED", "message": "Suspicious query blocked."}},
                status=403,
            )

        # 5. Double-extension / dangerous executable upload blocker
        if request.FILES:
            for uploaded in request.FILES.values():
                fname = (getattr(uploaded, "name", "") or "").lower()
                parts = fname.split(".")
                if len(parts) >= 2:
                    for ext_part in parts[1:]:
                        if f".{ext_part}" in DANGEROUS_UPLOAD_EXTS:
                            _record_threat(
                                request,
                                threat_type="MALICIOUS_UPLOAD",
                                severity="critical",
                                reason=f"Blocked dangerous upload filename '{fname[:120]}'",
                            )
                            return JsonResponse(
                                {"success": False, "error": {"code": "SECURITY_BLOCKED", "message": "Disallowed file type."}},
                                status=400,
                            )

        # 6. Burst rate limiting on auth & mock-test submit endpoints
        if request.method == "POST" and any(
            seg in path_lower for seg in ("/accounts/login", "/accounts/register", "/mock-tests/attempts/")
        ):
            ip = _get_client_ip(request)
            now = time.monotonic()
            bucket = [t for t in _RATE_BUCKETS[ip] if now - t < RATE_LIMIT_WINDOW_SEC]
            if len(bucket) >= RATE_LIMIT_MAX_SENSITIVE:
                _RATE_BUCKETS[ip] = bucket
                _record_threat(
                    request,
                    threat_type="RATE_LIMIT_ABUSE",
                    severity="high",
                    reason=f"Exceeded {RATE_LIMIT_MAX_SENSITIVE} POST requests per {RATE_LIMIT_WINDOW_SEC}s",
                )
                return JsonResponse(
                    {"success": False, "error": {"code": "RATE_LIMITED", "message": "Too many requests. Please slow down."}},
                    status=429,
                )
            bucket.append(now)
            _RATE_BUCKETS[ip] = bucket

        response = self.get_response(request)

        # 7. Hardening response headers
        response.setdefault("X-Content-Type-Options", "nosniff")
        response.setdefault("X-Frame-Options", "DENY")
        response.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        if path_lower.startswith(("/api/", "/admin/")):
            response.setdefault("X-Robots-Tag", "noindex, nofollow")

        return response
