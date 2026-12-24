"""Production settings for STUDYVERSE AI (fail-closed on missing secrets)."""
import os
from .base import *  # noqa: F401,F403

DEBUG = False
if os.environ.get("DJANGO_SECRET_KEY", "").startswith(("dev-insecure", "REPLACE_")) or not os.environ.get("DJANGO_SECRET_KEY"):
    raise RuntimeError("DJANGO_SECRET_KEY must be set to a strong secret in production.")
if not os.environ.get("INTEGRATION_MASTER_KEY") or os.environ.get("INTEGRATION_MASTER_KEY", "").startswith("REPLACE_"):
    raise RuntimeError("INTEGRATION_MASTER_KEY must be configured securely in production.")

# Reverse-proxy HTTPS support (Render / Railway / Nginx)
SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO", "https")
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
SESSION_COOKIE_SAMESITE = "None"
CSRF_COOKIE_SAMESITE = "None"
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = "DENY"

# Static files via WhiteNoise
STATIC_ROOT = BASE_DIR / "staticfiles"  # noqa: F405
if "whitenoise.middleware.WhiteNoiseMiddleware" not in MIDDLEWARE:  # noqa: F405
    MIDDLEWARE = [  # noqa: F405
        MIDDLEWARE[0],  # noqa: F405
        "whitenoise.middleware.WhiteNoiseMiddleware",
        *MIDDLEWARE[1:],  # noqa: F405
    ]

# Cross-origin Web (Vercel) + Mobile API support
CORS_ALLOW_CREDENTIALS = True
_cors = [o.strip() for o in os.environ.get("CORS_ALLOWED_ORIGINS", "").split(",") if o.strip()]
if _cors:
    CORS_ALLOWED_ORIGINS = _cors
_csrf = [o.strip() for o in os.environ.get("CSRF_TRUSTED_ORIGINS", "").split(",") if o.strip()]
if _csrf:
    CSRF_TRUSTED_ORIGINS = _csrf
