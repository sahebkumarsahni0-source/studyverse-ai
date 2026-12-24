from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny

from apps.core.responses import api_response
from .models import Language


@api_view(["GET"])
@permission_classes([AllowAny])
def list_languages(_request):
    items = list(
        Language.objects.filter(is_active=True).values(
            "code", "name", "native_name", "is_rtl", "support_tier"
        )
    )
    return api_response({"languages": items})
