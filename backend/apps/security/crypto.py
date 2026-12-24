"""Fail-closed encryption helpers for Addendum A IntegrationSecretReference."""
from __future__ import annotations

import base64
import hashlib
from cryptography.fernet import Fernet, InvalidToken
from django.conf import settings


class SecretEncryptionError(RuntimeError):
    """Raised when encryption/decryption fails or master key is unavailable."""


def _get_fernet() -> Fernet:
    raw_key = getattr(settings, "INTEGRATION_MASTER_KEY", "") or ""
    if not raw_key or raw_key.startswith("REPLACE_"):
        raise SecretEncryptionError("INTEGRATION_MASTER_KEY is not configured.")
    # Derive deterministic 32-byte urlsafe base64 key if a passphrase was supplied
    try:
        return Fernet(raw_key.encode("utf-8"))
    except (ValueError, TypeError):
        digest = hashlib.sha256(raw_key.encode("utf-8")).digest()
        return Fernet(base64.urlsafe_b64encode(digest))


def encrypt_secret(plaintext: str) -> str:
    if not plaintext:
        raise SecretEncryptionError("Cannot encrypt empty secret.")
    token = _get_fernet().encrypt(plaintext.encode("utf-8"))
    return token.decode("utf-8")


def decrypt_secret(ciphertext: str) -> str:
    try:
        plaintext = _get_fernet().decrypt(ciphertext.encode("utf-8"))
        return plaintext.decode("utf-8")
    except InvalidToken as exc:
        raise SecretEncryptionError("Failed to decrypt secret: invalid token or rotated master key.") from exc


def mask_secret(plaintext: str) -> str:
    if not plaintext:
        return ""
    if len(plaintext) <= 4:
        return "••••"
    return f"••••••••{plaintext[-4:]}"
