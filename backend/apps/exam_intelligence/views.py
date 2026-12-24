"""Part D Exam Intelligence, Official Syllabus & Question Verification API views."""
from __future__ import annotations

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAdminUser, IsAuthenticated

from apps.content_ingestion.models import ImportJobLog
from apps.core.responses import api_response
from apps.exams.models import (
    BoardAuthority,
    Exam,
    ExamCategory,
    ExamConfigVersion,
    SyllabusChangeRecord,
    Topic,
)
from apps.question_bank.models import Question, SourceType, VerificationStatus
from .models import ExamIntelligenceAuditLog, SyllabusNotification, TopicPriorityScore
from .services import (
    compare_syllabus_versions,
    compute_topic_priority_score,
    detect_and_group_duplicates,
    validate_source_url,
    verify_question_status,
)


def _serialize_version(v: ExamConfigVersion) -> dict:
    return {
        "id": str(v.id),
        "version_number": v.version_number,
        "label": v.label,
        "is_current": v.is_current,
        "is_locked": v.is_locked,
        "applicable_year": v.applicable_year,
        "effective_date": v.effective_date.isoformat() if v.effective_date else None,
        "official_source_url": v.official_source_url,
        "verification_status": v.verification_status,
        "last_verified_at": v.last_verified_at.isoformat() if v.last_verified_at else None,
        "syllabus_change_notes": v.syllabus_change_notes,
        "config": v.config_json,
    }


def _serialize_question(q: Question) -> dict:
    return {
        "id": str(q.id),
        "topic_id": str(q.topic_id),
        "topic_name": q.topic.name,
        "chapter_name": q.topic.chapter.name,
        "subject_name": q.topic.chapter.subject.name,
        "source_type": q.source_type,
        "source_type_label": q.get_source_type_display(),
        "verification_status": q.verification_status,
        "difficulty": q.difficulty,
        "question_type": q.question_type,
        "marks": str(q.marks) if q.marks is not None else None,
        "exam_year": q.exam_year,
        "prompt_text": q.prompt_text,
        "options": q.options_json,
        "source_url": q.source_url,
        "pyq_source": {
            "year": q.pyq_source.year,
            "shift_label": q.pyq_source.shift_label,
            "official_paper_ref": q.pyq_source.official_paper_ref,
            "official_url": q.pyq_source.official_url,
        }
        if q.pyq_source_id
        else None,
        "is_outdated": q.is_outdated,
        "duplicate_group_id": q.duplicate_group_id,
        "has_conflicting_answer": q.has_conflicting_answer,
        "last_verified_at": q.last_verified_at.isoformat() if q.last_verified_at else None,
    }


# ── EXISTING ENDPOINT (PRESERVED) ────────────────────────────────────────────

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def topic_priorities(request):
    qs = TopicPriorityScore.objects.select_related("exam", "topic").order_by("-score")
    exam_slug = request.GET.get("exam")
    if exam_slug:
        qs = qs.filter(exam__slug=exam_slug)
    data = [
        {
            "exam": p.exam.slug,
            "topic_id": str(p.topic_id),
            "topic_name": p.topic.name,
            "pyq_frequency_count": p.pyq_frequency_count,
            "priority_tier": p.priority_tier,
            "score": str(p.score),
            "official_weightage": str(p.official_weightage) if p.official_weightage is not None else None,
            "weightage_is_official": p.weightage_is_official,
            "explanation": p.explanation,
            "evidence": p.evidence_json,
        }
        for p in qs[:100]
    ]
    return api_response({"priorities": data})


# ── STUDENT-FACING EXAM, SYLLABUS & VERIFIED QUESTION ENDPOINTS ──────────────

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def exam_list(request):
    qs = Exam.objects.filter(is_active=True).select_related("category", "authority").order_by("name")
    cat = request.GET.get("category")
    if cat:
        qs = qs.filter(category__slug=cat)
    exams = []
    for e in qs[:100]:
        curr = e.versions.filter(is_current=True).first()
        exams.append(
            {
                "id": str(e.id),
                "slug": e.slug,
                "name": e.name,
                "name_hi": e.name_hi,
                "category": e.category.name,
                "authority": e.authority.name,
                "authority_code": e.authority.code,
                "official_website": e.authority.official_website,
                "current_version": _serialize_version(curr) if curr else None,
            }
        )
    return api_response({"exams": exams})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def exam_detail(request, slug: str):
    exam = get_object_or_404(Exam.objects.select_related("category", "authority"), slug=slug, is_active=True)
    versions = [_serialize_version(v) for v in exam.versions.order_by("-version_number")]
    return api_response(
        {
            "exam": {
                "id": str(exam.id),
                "slug": exam.slug,
                "name": exam.name,
                "name_hi": exam.name_hi,
                "description": exam.description,
                "category": exam.category.name,
                "authority": exam.authority.name,
                "authority_code": exam.authority.code,
                "official_website": exam.authority.official_website,
            },
            "versions": versions,
        }
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def exam_syllabus_tree(request, slug: str):
    exam = get_object_or_404(Exam, slug=slug, is_active=True)
    ver_num = request.GET.get("version")
    if ver_num:
        version = get_object_or_404(ExamConfigVersion, exam=exam, version_number=int(ver_num))
    else:
        version = exam.versions.filter(is_current=True).first() or exam.versions.order_by("-version_number").first()
    if not version:
        return api_response({"exam": exam.slug, "version": None, "stages": []})
    stages = []
    for st in version.stages.prefetch_related("subjects__chapters__topics").all():
        subjects = []
        for s in st.subjects.all():
            chapters = []
            for c in s.chapters.all():
                chapters.append(
                    {
                        "id": str(c.id),
                        "name": c.name,
                        "topics": [{"id": str(t.id), "name": t.name} for t in c.topics.all()],
                    }
                )
            subjects.append({"id": str(s.id), "name": s.name, "chapters": chapters})
        stages.append({"id": str(st.id), "name": st.name, "subjects": subjects})
    return api_response({"exam": exam.slug, "version": _serialize_version(version), "stages": stages})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def exam_versions_list(request, slug: str):
    exam = get_object_or_404(Exam, slug=slug, is_active=True)
    versions = [_serialize_version(v) for v in exam.versions.order_by("-version_number")]
    diffs = [
        {
            "from_version": d.from_version.version_number,
            "to_version": d.to_version.version_number,
            "added_count": len(d.added_topics_json),
            "removed_count": len(d.removed_topics_json),
            "modified_count": len(d.modified_topics_json),
            "outdated_questions_flagged": d.outdated_questions_flagged,
            "summary": d.summary,
        }
        for d in SyllabusChangeRecord.objects.filter(exam=exam).select_related("from_version", "to_version").order_by("-created_at")
    ]
    return api_response({"exam": exam.slug, "versions": versions, "changes": diffs})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def important_questions_list(request, slug: str):
    """Students only see PUBLISHED, non-outdated questions with clear source_type labels."""
    exam = get_object_or_404(Exam, slug=slug, is_active=True)
    qs = (
        Question.objects.filter(
            topic__chapter__subject__stage__version__exam=exam,
            verification_status=VerificationStatus.PUBLISHED,
            is_outdated=False,
        )
        .select_related("topic__chapter__subject", "pyq_source")
        .order_by("-created_at")[:100]
    )
    return api_response({"exam": exam.slug, "questions": [_serialize_question(q) for q in qs]})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def verified_pyq_list(request, slug: str):
    """Strictly Verified Official PYQs only (never includes AI-generated or unverified questions)."""
    exam = get_object_or_404(Exam, slug=slug, is_active=True)
    qs = (
        Question.objects.filter(
            topic__chapter__subject__stage__version__exam=exam,
            source_type=SourceType.VERIFIED_PYQ,
            verification_status=VerificationStatus.PUBLISHED,
            is_outdated=False,
        )
        .select_related("topic__chapter__subject", "pyq_source")
        .order_by("-exam_year", "-created_at")[:100]
    )
    return api_response({"exam": exam.slug, "pyqs": [_serialize_question(q) for q in qs]})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def question_source_detail(request, pk):
    q = get_object_or_404(
        Question.objects.select_related("topic__chapter__subject", "pyq_source", "syllabus_version"), pk=pk
    )
    # Students cannot inspect unpublished drafts/rejected questions
    if not request.user.is_staff and q.verification_status != VerificationStatus.PUBLISHED:
        return api_response(
            success=False, error={"code": "FORBIDDEN", "message": "Unpublished question is not accessible."}, status=403
        )
    return api_response({"question": _serialize_question(q)})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def syllabus_notifications(request):
    qs = SyllabusNotification.objects.filter(is_active=True).select_related("exam", "syllabus_version").order_by("-created_at")
    exam_slug = request.GET.get("exam")
    if exam_slug:
        qs = qs.filter(exam__slug=exam_slug)
    return api_response(
        {
            "notifications": [
                {
                    "id": str(n.id),
                    "exam": n.exam.slug,
                    "version": n.syllabus_version.version_number,
                    "title": n.title,
                    "message": n.message,
                    "created_at": n.created_at.isoformat(),
                }
                for n in qs[:50]
            ]
        }
    )


# ── ADMIN-ONLY EXAM INTELLIGENCE & VERIFICATION ENDPOINTS ────────────────────

@api_view(["POST"])
@permission_classes([IsAdminUser])
def admin_create_exam(request):
    name = (request.data.get("name") or "").strip()
    slug = (request.data.get("slug") or "").strip()
    category_slug = (request.data.get("category_slug") or "").strip()
    authority_code = (request.data.get("authority_code") or "").strip()
    if not name or not slug or not category_slug or not authority_code:
        return api_response(
            success=False,
            error={"code": "VALIDATION_ERROR", "message": "name, slug, category_slug and authority_code are required."},
            status=400,
        )
    category = get_object_or_404(ExamCategory, slug=category_slug)
    authority = get_object_or_404(BoardAuthority, code=authority_code)
    exam = Exam.objects.create(
        category=category,
        authority=authority,
        slug=slug,
        name=name,
        name_hi=(request.data.get("name_hi") or "").strip(),
        description=(request.data.get("description") or "").strip(),
    )
    ExamIntelligenceAuditLog.objects.create(
        actor=request.user,
        action="create_exam",
        target_type="Exam",
        target_id=str(exam.id),
        details_json={"slug": exam.slug, "authority": authority.code},
    )
    return api_response({"id": str(exam.id), "slug": exam.slug, "name": exam.name}, status=201)


@api_view(["POST"])
@permission_classes([IsAdminUser])
def admin_compare_syllabus(request):
    from_id = request.data.get("from_version_id")
    to_id = request.data.get("to_version_id")
    if not from_id or not to_id:
        return api_response(
            success=False,
            error={"code": "VALIDATION_ERROR", "message": "from_version_id and to_version_id are required."},
            status=400,
        )
    v1 = get_object_or_404(ExamConfigVersion, pk=from_id)
    v2 = get_object_or_404(ExamConfigVersion, pk=to_id)
    try:
        result = compare_syllabus_versions(v1, v2, actor=request.user)
    except ValueError as exc:
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": str(exc)}, status=400)
    return api_response(result)


@api_view(["POST"])
@permission_classes([IsAdminUser])
def admin_approve_syllabus(request, pk):
    ver = get_object_or_404(ExamConfigVersion, pk=pk)
    if ver.is_locked:
        return api_response(
            success=False, error={"code": "ALREADY_LOCKED", "message": "Syllabus version is already locked."}, status=400
        )
    with transaction.atomic():
        ExamConfigVersion.objects.filter(exam=ver.exam, is_current=True).exclude(pk=ver.pk).update(is_current=False)
        ver.is_current = True
        ver.verification_status = "official_verified"
        ver.last_verified_at = timezone.now()
        ver.is_locked = True
        ver.save()
        ExamIntelligenceAuditLog.objects.create(
            actor=request.user,
            action="approve_syllabus_version",
            target_type="ExamConfigVersion",
            target_id=str(ver.id),
            details_json={"exam": ver.exam.slug, "version_number": ver.version_number},
        )
    return api_response({"version": _serialize_version(ver)})


@api_view(["POST"])
@permission_classes([IsAdminUser])
def admin_validate_source(request):
    url = (request.data.get("url") or "").strip()
    authority_code = (request.data.get("authority_code") or "").strip()
    authority = BoardAuthority.objects.filter(code=authority_code).first() if authority_code else None
    result = validate_source_url(url, authority=authority)
    ExamIntelligenceAuditLog.objects.create(
        actor=request.user,
        action="validate_source_url",
        target_type="URL",
        target_id=url[:64],
        details_json=result,
    )
    return api_response(result)


@api_view(["GET"])
@permission_classes([IsAdminUser])
def admin_verification_queue(request):
    qs = (
        Question.objects.filter(
            verification_status__in=(
                VerificationStatus.DRAFT,
                VerificationStatus.AI_CHECKED,
                VerificationStatus.PENDING_REVIEW,
                VerificationStatus.OUTDATED,
            )
        )
        .select_related("topic__chapter__subject", "pyq_source")
        .order_by("-created_at")[:100]
    )
    return api_response({"queue": [_serialize_question(q) for q in qs]})


@api_view(["POST"])
@permission_classes([IsAdminUser])
def admin_verify_question(request, pk):
    q = get_object_or_404(Question, pk=pk)
    target_status = (request.data.get("target_status") or "").strip()
    official_ref = (request.data.get("official_paper_ref") or "").strip()
    promote_pyq = bool(request.data.get("promote_to_verified_pyq", False))
    try:
        q = verify_question_status(
            q, request.user, target_status, official_paper_ref=official_ref, promote_to_verified_pyq=promote_pyq
        )
    except ValueError as exc:
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": str(exc)}, status=400)
    return api_response({"question": _serialize_question(q)})


@api_view(["POST"])
@permission_classes([IsAdminUser])
def admin_scan_duplicates(request):
    exam_slug = (request.data.get("exam_slug") or "").strip()
    exam = get_object_or_404(Exam, slug=exam_slug) if exam_slug else None
    result = detect_and_group_duplicates(exam=exam, actor=request.user)
    return api_response(result)


@api_view(["POST"])
@permission_classes([IsAdminUser])
def admin_recompute_priority(request):
    exam = get_object_or_404(Exam, slug=(request.data.get("exam_slug") or "").strip())
    topic = get_object_or_404(Topic, pk=request.data.get("topic_id"))
    official_w = request.data.get("official_weightage", None)
    obj = compute_topic_priority_score(exam, topic, official_weightage=official_w, actor=request.user)
    return api_response(
        {
            "id": str(obj.id),
            "exam": exam.slug,
            "topic": topic.name,
            "score": str(obj.score),
            "priority_tier": obj.priority_tier,
            "weightage_is_official": obj.weightage_is_official,
            "explanation": obj.explanation,
            "evidence": obj.evidence_json,
        }
    )


@api_view(["GET"])
@permission_classes([IsAdminUser])
def admin_ingestion_jobs(request):
    jobs = ImportJobLog.objects.select_related("source").order_by("-created_at")[:50]
    return api_response(
        {
            "jobs": [
                {
                    "id": str(j.id),
                    "source": j.source.name,
                    "status": j.status,
                    "discovered_count": j.discovered_count,
                    "downloaded_count": j.downloaded_count,
                    "extracted_count": j.extracted_count,
                    "duplicate_count": j.duplicate_count,
                    "rejected_count": j.rejected_count,
                    "created_at": j.created_at.isoformat(),
                }
                for j in jobs
            ]
        }
    )
