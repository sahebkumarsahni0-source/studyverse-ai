from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.core.responses import api_response
from .models import VideoCourse


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def courses(request):
    qs = VideoCourse.objects.select_related("exam").filter(is_published=True)
    exam_slug = request.GET.get("exam")
    if exam_slug:
        qs = qs.filter(exam__slug=exam_slug)
    data = [
        {
            "id": str(c.id),
            "exam": c.exam.slug,
            "title": c.title,
            "lessons": list(c.lessons.order_by("order").values("id", "title", "stream_url", "duration_seconds", "offline_allowed")),
        }
        for c in qs[:50]
    ]
    return api_response({"courses": data})
