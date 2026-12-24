from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny

from apps.core.responses import api_response
from .models import Exam, ExamCategory


@api_view(["GET"])
@permission_classes([AllowAny])
def list_categories(_request):
    items = list(
        ExamCategory.objects.filter(is_active=True).values(
            "id", "slug", "name", "name_hi", "display_order"
        )
    )
    return api_response({"categories": items})


@api_view(["GET"])
@permission_classes([AllowAny])
def list_exams(request):
    qs = Exam.objects.filter(is_active=True).select_related("category", "authority")
    category_slug = request.GET.get("category")
    if category_slug:
        qs = qs.filter(category__slug=category_slug)
    data = [
        {
            "id": str(e.id),
            "slug": e.slug,
            "name": e.name,
            "name_hi": e.name_hi,
            "category": e.category.slug,
            "authority": e.authority.code,
        }
        for e in qs
    ]
    return api_response({"exams": data})


@api_view(["GET"])
@permission_classes([AllowAny])
def exam_syllabus(_request, slug: str):
    exam = get_object_or_404(Exam, slug=slug, is_active=True)
    version = exam.versions.filter(is_current=True).first()
    if not version:
        return api_response({"exam": exam.slug, "version": None, "stages": []})
    stages = []
    for st in version.stages.prefetch_related("subjects__chapters__topics"):
        stages.append(
            {
                "name": st.name,
                "subjects": [
                    {
                        "name": sub.name,
                        "name_hi": sub.name_hi,
                        "chapters": [
                            {
                                "name": ch.name,
                                "name_hi": ch.name_hi,
                                "topics": [{"id": str(t.id), "name": t.name, "name_hi": t.name_hi} for t in ch.topics.all()],
                            }
                            for ch in sub.chapters.all()
                        ],
                    }
                    for sub in st.subjects.all()
                ],
            }
        )
    return api_response(
        {"exam": exam.slug, "version": version.version_number, "label": version.label, "stages": stages}
    )
