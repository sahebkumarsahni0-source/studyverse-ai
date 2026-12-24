"""Core health and public platform metadata views."""
from django.db import connection
from django.http import JsonResponse
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny

from .models import FeatureFlag
from .responses import api_response


def health_check(_request):
    db_ok = True
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
    except Exception:
        db_ok = False
    status_code = 200 if db_ok else 503
    return JsonResponse(
        {"status": "healthy" if db_ok else "degraded", "database": db_ok, "service": "studyverse_ai_api"},
        status=status_code,
    )


@api_view(["GET"])
@permission_classes([AllowAny])
def public_flags(_request):
    flags = list(FeatureFlag.objects.values("key", "is_enabled", "rollout_percentage"))
    return api_response({"flags": flags})
