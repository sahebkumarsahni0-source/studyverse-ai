from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.core.responses import api_response
from .models import CurrentAffairsArticle


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def list_articles(request):
    qs = CurrentAffairsArticle.objects.filter(is_published=True).order_by("-published_date")
    lang = request.GET.get("language")
    if lang:
        qs = qs.filter(language=lang)
    data = list(
        qs.values("id", "title", "summary", "language", "primary_source_name", "primary_source_url", "published_date")[:50]
    )
    return api_response({"articles": data})
