"""Stateless 30-day signed Bearer token authentication for STUDYVERSE AI mobile & web clients.

Uses Django's built-in TimestampSigner (HMAC-SHA256 with SECRET_KEY) so mobile users
stay logged in across app restarts, background idling, and cookie clears without requiring
any extra third-party packages or database token tables.
"""
from __future__ import annotations

from django.core import signing
from rest_framework.authentication import BaseAuthentication

from .models import User

TOKEN_SALT = "studyverse-mobile-auth-v1"
TOKEN_MAX_AGE_SECONDS = 60 * 60 * 24 * 30  # 30 days


def issue_auth_token(user: User) -> str:
    """Issue a 30-day cryptographically signed Bearer token for an active user."""
    signer = signing.TimestampSigner(salt=TOKEN_SALT)
    return signer.sign(f"{user.id}:{user.email.lower()}")


def verify_auth_token(token: str) -> User | None:
    """Verify signed Bearer token and return active User, or None if invalid/expired."""
    if not token:
        return None
    signer = signing.TimestampSigner(salt=TOKEN_SALT)
    try:
        raw = signer.unsign(token, max_age=TOKEN_MAX_AGE_SECONDS)
        user_id, email = raw.split(":", 1)
    except (signing.BadSignature, signing.SignatureExpired, ValueError):
        return None
    user = User.objects.filter(id=user_id, email__iexact=email, account_state="active").first()
    return user


class StudyVerseTokenAuthentication(BaseAuthentication):
    """DRF Authentication class accepting `Authorization: Bearer <signed_token>`."""

    keyword = "Bearer"

    def authenticate(self, request):
        auth_header = request.META.get("HTTP_AUTHORIZATION", "")
        if not auth_header or not auth_header.startswith(f"{self.keyword} "):
            return None
        token = auth_header[len(self.keyword) + 1 :].strip()
        if not token:
            return None
        user = verify_auth_token(token)
        if not user:
            return None
        return (user, token)
