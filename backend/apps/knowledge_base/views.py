"""REST API views for Centralized AI Knowledge & Learning Database (RAG + Admin)."""
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.accounts.permissions import require_permission
from apps.core.responses import api_response
from apps.exams.models import Exam
from .models import EmbeddingMigrationJob, EmbeddingModelRegistry, KnowledgeItem
from .pgvector_sql import get_hybrid_search_sql_reference, get_pgvector_setup_sql
from .services import (
    create_knowledge_item,
    cutover_embedding_model,
    detect_answer_conflict,
    get_admin_knowledge_overview,
    rag_answer,
    retrieve_for_student,
    rollback_embedding_model,
    run_reembedding_batch,
    start_reembedding_job,
    update_knowledge_item,
)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def student_retrieve(request):
    query = (request.data.get("query") or "").strip()
    if not query:
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "query is required."}, status=400)
    # Intentionally ignore any client-supplied exam_id / class_or_level — backend active profile strictly wins
    out = retrieve_for_student(
        request.user,
        query,
        include_ai_generated=bool(request.data.get("include_ai_generated", False)),
        top_k=min(int(request.data.get("top_k", 5)), 20),
        language=request.data.get("language") or None,
    )
    if not out["ok"]:
        return api_response(success=False, error={"code": out["error_code"], "message": out["message"]}, status=400)
    return api_response(out)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def student_rag_ask(request):
    query = (request.data.get("query") or "").strip()
    if not query:
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "query is required."}, status=400)
    out = rag_answer(
        request.user,
        query,
        language=request.data.get("language", "hi"),
        level=request.data.get("level", "beginner"),
    )
    return api_response(out)


@api_view(["GET"])
@permission_classes([require_permission("knowledge_base.manage")])
def admin_overview(_request):
    return api_response(get_admin_knowledge_overview())


@api_view(["GET", "POST"])
@permission_classes([require_permission("knowledge_base.manage")])
def admin_items(request):
    if request.method == "GET":
        qs = KnowledgeItem.objects.select_related("exam").filter(is_active=True).order_by("-updated_at")[:100]
        items = [
            {
                "id": str(i.id),
                "title": i.title,
                "question_text": i.question_text,
                "explanation": i.explanation,
                "correct_answer": i.correct_answer,
                "options_json": i.options_json,
                "content_origin": i.content_origin,
                "verification_status": i.verification_status,
                "exam": i.exam.slug if i.exam else None,
                "class_or_level": i.class_or_level,
                "subject_name": i.subject_name,
                "language": i.language,
                "current_version": i.current_version,
                "embedding_status": i.embedding_status,
                "source_url": i.source_url,
            }
            for i in qs
        ]
        return api_response({"items": items})

    data = request.data
    exam = None
    if data.get("exam_slug"):
        exam = get_object_or_404(Exam, slug=data["exam_slug"])
    try:
        item = create_knowledge_item(
            actor=request.user,
            title=data.get("title", ""),
            content_origin=data.get("content_origin", "ai_generated"),
            verification_status=data.get("verification_status", "draft"),
            exam=exam,
            class_or_level=data.get("class_or_level", ""),
            subject_name=data.get("subject_name", ""),
            chapter_name=data.get("chapter_name", ""),
            topic_name=data.get("topic_name", ""),
            language=data.get("language", "hi"),
            question_text=data.get("question_text", ""),
            options_json=data.get("options_json", []),
            correct_answer=data.get("correct_answer", ""),
            explanation=data.get("explanation", ""),
            source_name=data.get("source_name", ""),
            source_url=data.get("source_url", ""),
        )
    except ValidationError as exc:
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": str(exc)}, status=400)
    return api_response({"id": str(item.id), "version": item.current_version, "embedding_status": item.embedding_status}, status=201)


@api_view(["PATCH"])
@permission_classes([require_permission("knowledge_base.manage")])
def admin_update_item(request, pk):
    item = get_object_or_404(KnowledgeItem, pk=pk)
    try:
        updated = update_knowledge_item(
            item,
            updates=dict(request.data),
            change_reason=request.data.get("change_reason", "Admin update"),
            actor=request.user,
        )
    except ValidationError as exc:
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": str(exc)}, status=400)
    return api_response({"id": str(updated.id), "version": updated.current_version, "embedding_status": updated.embedding_status})


@api_view(["POST"])
@permission_classes([require_permission("knowledge_base.manage")])
def admin_check_answer_conflict(request, pk):
    item = get_object_or_404(KnowledgeItem, pk=pk)
    result = detect_answer_conflict(request.data.get("candidate_answer", ""), item)
    return api_response(result)


@api_view(["POST"])
@permission_classes([require_permission("knowledge_base.manage")])
def admin_start_reembed(request):
    target_id = request.data.get("target_model_id")
    target = get_object_or_404(EmbeddingModelRegistry, pk=target_id)
    job = start_reembedding_job(target, actor=request.user)
    if request.data.get("run_immediately", False):
        job = run_reembedding_batch(job, batch_size=int(request.data.get("batch_size", 200)))
    return api_response(
        {
            "job_id": str(job.id),
            "status": job.status,
            "total_chunks": job.total_chunks,
            "processed_chunks": job.processed_chunks,
        }
    )


@api_view(["POST"])
@permission_classes([require_permission("knowledge_base.manage")])
def admin_cutover_reembed(_request, pk):
    job = get_object_or_404(EmbeddingMigrationJob, pk=pk)
    try:
        model = cutover_embedding_model(job)
    except ValueError as exc:
        return api_response(success=False, error={"code": "INVALID_STATE", "message": str(exc)}, status=400)
    return api_response({"job_id": str(job.id), "status": job.status, "active_model": str(model)})


@api_view(["POST"])
@permission_classes([require_permission("knowledge_base.manage")])
def admin_rollback_reembed(_request, pk):
    job = get_object_or_404(EmbeddingMigrationJob, pk=pk)
    try:
        model = rollback_embedding_model(job)
    except ValueError as exc:
        return api_response(success=False, error={"code": "INVALID_STATE", "message": str(exc)}, status=400)
    return api_response({"job_id": str(job.id), "status": job.status, "active_model": str(model)})


@api_view(["GET"])
@permission_classes([require_permission("knowledge_base.manage")])
def admin_pgvector_sql(_request):
    return api_response(
        {
            "setup_ddl": get_pgvector_setup_sql(768),
            "hybrid_search_sql": get_hybrid_search_sql_reference(),
        }
    )
