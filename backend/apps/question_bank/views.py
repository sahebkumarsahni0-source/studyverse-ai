from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny

from apps.core.responses import api_response
from .models import Question, QuestionCollection, VerificationStatus


@api_view(["GET"])
@permission_classes([AllowAny])
def list_questions(request):
    qs = Question.objects.filter(verification_status=VerificationStatus.PUBLISHED).select_related("topic")
    source_type = request.GET.get("source_type")
    if source_type:
        qs = qs.filter(source_type=source_type)
    topic_id = request.GET.get("topic_id")
    if topic_id:
        qs = qs.filter(topic_id=topic_id)
    # Never expose answer key in practice list unless explicitly requested? Keep separate practice/review flags clean
    data = [
        {
            "id": str(q.id),
            "topic_id": str(q.topic_id),
            "source_type": q.source_type,
            "difficulty": q.difficulty,
            "prompt_text": q.prompt_text,
            "prompt_text_hi": q.prompt_text_hi,
            "options": q.options_json,
        }
        for q in qs[:50]
    ]
    return api_response({"questions": data})


@api_view(["GET"])
@permission_classes([AllowAny])
def list_collections(_request):
    items = list(
        QuestionCollection.objects.filter(is_published=True).values("id", "title", "collection_type", "exam_id")
    )
    return api_response({"collections": items})
