from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny

from apps.core.responses import api_response
from .india_catalog import filter_catalog, get_subjects_for_selection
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
def all_india_catalog(request):
    """Cascading All-India Exam Hub catalog filtered by State, Category, and Search query."""
    state = (request.GET.get("state") or "").strip()
    category = (request.GET.get("category") or "").strip()
    query = (request.GET.get("q") or "").strip()
    return api_response(filter_catalog(state_code=state, category=category, query=query))


@api_view(["GET"])
@permission_classes([AllowAny])
def exam_subjects_view(request):
    """Return ONLY the real researched subjects for the exact Exam + Class + Stream."""
    exam_slug = (request.GET.get("exam_slug") or "").strip()
    class_level = (request.GET.get("class_level") or "").strip()
    stream = (request.GET.get("stream") or "").strip()
    if not exam_slug:
        return api_response(
            success=False,
            error={"code": "VALIDATION_ERROR", "message": "exam_slug query parameter is required."},
            status=400,
        )
    return api_response(get_subjects_for_selection(exam_slug=exam_slug, class_level=class_level, stream=stream))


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
