"""All-India 12-Language Localization API (Hindi, English, Bengali, Tamil, Telugu, Marathi, Gujarati, Kannada, Malayalam, Punjabi, Odia, Urdu)."""
from __future__ import annotations

from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny

from apps.core.responses import api_response
from .models import Language

ALL_INDIA_LANGUAGES = [
    ("hi", "Hindi", "हिन्दी", False, "tier_1"),
    ("en", "English", "English", False, "tier_1"),
    ("bn", "Bengali", "বাংলা", False, "tier_1"),
    ("ta", "Tamil", "தமிழ்", False, "tier_1"),
    ("te", "Telugu", "తెలుగు", False, "tier_1"),
    ("mr", "Marathi", "मराठी", False, "tier_1"),
    ("gu", "Gujarati", "ગુજરાતી", False, "tier_1"),
    ("kn", "Kannada", "ಕನ್ನಡ", False, "tier_1"),
    ("ml", "Malayalam", "മലയാളം", False, "tier_1"),
    ("pa", "Punjabi", "ਪੰਜਾਬੀ", False, "tier_1"),
    ("or", "Odia", "ଓଡ଼ିଆ", False, "tier_1"),
    ("ur", "Urdu", "اردو", True, "tier_1"),
]


def ensure_all_india_languages():
    existing = set(Language.objects.values_list("code", flat=True))
    to_create = [
        Language(code=code, name=name, native_name=native, is_rtl=rtl, support_tier=tier, is_active=True)
        for code, name, native, rtl, tier in ALL_INDIA_LANGUAGES
        if code not in existing
    ]
    if to_create:
        Language.objects.bulk_create(to_create, ignore_conflicts=True)


@api_view(["GET"])
@permission_classes([AllowAny])
def list_languages(_request):
    ensure_all_india_languages()
    items = list(
        Language.objects.filter(is_active=True)
        .order_by("code")
        .values("code", "name", "native_name", "is_rtl", "support_tier")
    )
    return api_response({"languages": items, "total": len(items)})
