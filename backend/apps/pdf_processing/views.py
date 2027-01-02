from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.accounts.permissions import require_permission
from apps.core.responses import api_response
from apps.personalization.services import get_or_create_profile
from django.db.models import Count
from .models import PDFDocument, PDFExtractedQuestion, PDFStudyProgress, StudyPDFResource
from .official_library import ensure_default_official_pdfs
from .services import approve_and_publish_pdf_question, get_next_pdf_question_for_student


import re as _re

_COMPETITIVE_EXAM_ALIASES = [
    (("rrb", "railway", "ntpc", "group d", "group-d", "groupd", "alp", "rpf", "gdce"), ["railway-ntpc-groupd"]),
    (("upsc", "ias", "ips", "ifs", "cse", "civil service"), ["upsc-cse"]),
    (("nda", "cds", "cdse", "afcat", "defence", "army", "agniveer", "navy", "airforce"), ["nda", "police-defence-all", "upsc-cse"]),
    (("ssc", "cgl", "chsl", "mts", "cpo", "steno", "gd"), ["ssc-cgl", "police-defence-all"]),
    (("bpsc", "bssc", "bpssc", "bihar daroga", "bihar police", "bihar ssc"), ["bpsc", "police-defence-all"]),
    (("uppsc", "upsssc", "pet", "lekhpal", "up police", "mppsc", "rpsc", "ras", "state pcs"), ["uppsc-pcs", "police-defence-all"]),
    (("bank", "sbi", "ibps", "rbi", "nabard", "lic", "po", "clerk"), ["banking-ibps-sbi"]),
    (("police", "daroga", "constable", "si", "crpf", "bsf", "cisf", "itbp"), ["police-defence-all"]),
    (("ctet", "tet", "stet", "uptet", "btet", "tre", "teacher", "kvs", "nvs", "dsssb"), ["ctet-bpsc-tre"]),
    (("neet", "aiims", "medical"), ["neet-ug"]),
    (("jee", "iit", "nit", "engineering"), ["jee-main"]),
    (("cuet",), ["cuet-ug"]),
]


def _resolve_competitive_slugs(exam_raw: str) -> list[str]:
    norm = (exam_raw or "").strip().lower().replace("_", " ").replace("-", " ")
    if not norm:
        return []
    matched: list[str] = []
    for keywords, slugs in _COMPETITIVE_EXAM_ALIASES:
        if any(kw in norm for kw in keywords):
            for sl in slugs:
                if sl not in matched:
                    matched.append(sl)
    return matched


def _is_school_class_label(value: str) -> bool:
    return bool(_re.match(r"^class\s*\d{1,2}$", (value or "").strip(), _re.IGNORECASE))


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def student_scoped_pdf_library(request):
    """Strictly scope visible PDFs to the student's selected Class/Exam (handles both School Classes 1-12 and State+Competitive Exams like Bihar + RRB Group D)."""
    profile = get_or_create_profile(request.user)
    class_filter = (request.GET.get("class_or_level") or profile.class_or_board or "").strip()
    exam_filter = (request.GET.get("exam") or profile.selected_exam or "").strip()
    subject_filter = (request.GET.get("subject") or "").strip()

    is_school_class = _is_school_class_label(class_filter)
    comp_slugs = _resolve_competitive_slugs(exam_filter)

    qs = PDFDocument.objects.filter(status__in=("published", "preview_ready"))
    if is_school_class:
        qs = qs.filter(Q(class_or_level__iexact=class_filter) | Q(class_or_level__icontains=class_filter))
    elif exam_filter:
        exam_clean = exam_filter.replace("-", " ").replace("_", " ")
        q_doc = Q(class_or_level__icontains=exam_clean) | Q(title__icontains=exam_clean)
        for sl in comp_slugs:
            q_doc |= Q(class_or_level__icontains=sl) | Q(title__icontains=sl.split("-")[0])
        qs = qs.filter(q_doc)
    elif class_filter:
        qs = qs.filter(Q(class_or_level__iexact=class_filter) | Q(class_or_level__icontains=class_filter))

    if subject_filter:
        qs = qs.filter(subject_name__icontains=subject_filter)
    elif is_school_class and profile.selected_subjects_json:
        sub_q = Q()
        for s in profile.selected_subjects_json:
            if isinstance(s, str) and s.strip():
                sub_q |= Q(subject_name__icontains=s.strip())
        if sub_q:
            qs = qs.filter(sub_q)

    docs = list(
        qs.values(
            "id", "title", "class_or_level", "subject_name", "total_pages", "processed_pages", "status", "created_at"
        ).order_by("-created_at")[:100]
    )

    # Strictly scoped Official Public + Admin Class-wise/Exam-wise PDF Library (zero cross-class leakage)
    ensure_default_official_pdfs()
    res_qs = StudyPDFResource.objects.filter(is_active=True)
    if is_school_class:
        # School student: ONLY match their exact Class (e.g. "Class 10") — NEVER mix Class 12 or Competitive!
        res_qs = res_qs.filter(class_or_level__iexact=class_filter)
        if exam_filter and exam_filter.lower() in ("cbse", "bihar-board", "up-board", "icse"):
            res_qs = res_qs.filter(Q(exam_slug__iexact=exam_filter) | Q(exam_slug="all-boards"))
    elif exam_filter:
        # Competitive exam student (even if class_or_board stores State like "Bihar" or "UP"):
        # Match their exact competitive exam family!
        exam_clean = exam_filter.replace("-", " ").replace("_", " ").strip()
        q_exam = Q(exam_slug__iexact=exam_filter) | Q(exam_name__icontains=exam_clean) | Q(title__icontains=exam_clean)
        if comp_slugs:
            q_exam |= Q(exam_slug__in=comp_slugs)
        res_qs = res_qs.filter(class_or_level__iexact="Competitive").filter(q_exam)
        # If state is Bihar/UP and exact exam returned nothing, fallback to state/all competitive PDFs
        if not res_qs.exists():
            res_qs = StudyPDFResource.objects.filter(is_active=True, class_or_level__iexact="Competitive")
    elif class_filter:
        exact_qs = res_qs.filter(Q(class_or_level__iexact=class_filter) | Q(exam_name__icontains=class_filter))
        res_qs = exact_qs if exact_qs.exists() else res_qs.filter(class_or_level__iexact="Competitive")
    else:
        res_qs = res_qs.filter(class_or_level__iexact="Class 10")

    if subject_filter:
        res_qs = res_qs.filter(Q(subject_name__icontains=subject_filter) | Q(subject_name__iexact="All Subjects"))
    elif is_school_class and profile.selected_subjects_json:
        sub_q = Q(subject_name__iexact="All Subjects")
        for s in profile.selected_subjects_json:
            if isinstance(s, str) and s.strip():
                sub_q |= Q(subject_name__icontains=s.strip())
        filtered_sub = res_qs.filter(sub_q)
        if filtered_sub.exists():
            res_qs = filtered_sub

    for r in res_qs[:60]:
        docs.append(
            {
                "id": str(r.id),
                "title": r.title,
                "exam_slug": r.exam_slug,
                "exam_name": r.exam_name,
                "class_or_level": r.class_or_level,
                "subject_name": r.subject_name,
                "pdf_url": r.pdf_url,
                "source_authority": r.source_authority,
                "total_pages": "Official PDF",
                "status": "published",
            }
        )

    return api_response(
        {
            "scoped_class": class_filter,
            "scoped_exam": exam_filter,
            "documents": docs,
        }
    )


@api_view(["GET"])
@permission_classes([require_permission("pdf_processing.manage")])
def admin_pdf_list(_request):
    docs = list(
        PDFDocument.objects.values(
            "id", "title", "class_or_level", "subject_name", "total_pages",
            "processed_pages", "failed_pages", "status", "created_at"
        ).order_by("-created_at")[:100]
    )
    return api_response({"documents": docs})


@api_view(["GET"])
@permission_classes([require_permission("pdf_processing.manage")])
def admin_pdf_extracted_questions(_request):
    rows = PDFExtractedQuestion.objects.select_related("document").filter(
        review_status__in=("pending_preview", "edited", "approved")
    ).order_by("document__created_at", "page_number", "question_index")[:200]
    return api_response({"questions": [
        {"id": str(q.id), "document_id": str(q.document_id), "document_title": q.document.title,
         "page_number": q.page_number, "question_index": q.question_index,
         "question_text": q.question_text, "options": q.options_json,
         "answer_key": q.answer_key, "explanation": q.explanation,
         "is_duplicate": q.is_duplicate, "quality_flags": q.quality_flags,
         "review_status": q.review_status}
        for q in rows
    ]})


@api_view(["GET"])
@permission_classes([require_permission("pdf_processing.manage")])
def admin_pdf_failed_pages(_request, pk):
    doc = get_object_or_404(PDFDocument, pk=pk)
    failed = list(
        doc.pages.filter(status__in=["failed", "ocr_needed"]).values(
            "page_number", "status", "ocr_provider_status", "error_message"
        )
    )
    return api_response({"document_id": str(doc.id), "failed_pages": failed})


@api_view(["POST"])
@permission_classes([require_permission("pdf_processing.manage")])
def admin_publish_question(request, pk):
    pq = get_object_or_404(PDFExtractedQuestion, pk=pk)
    try:
        updated = approve_and_publish_pdf_question(
            pq,
            actor=request.user,
            content_origin=request.data.get("content_origin", "teacher_verified"),
            verification_status=request.data.get("verification_status", "source_verified"),
        )
    except ValueError as exc:
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": str(exc)}, status=400)
    return api_response({"id": str(updated.id), "review_status": updated.review_status, "knowledge_item_id": str(updated.published_item_id)})


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def student_pdf_resume(request, pk):
    doc = get_object_or_404(PDFDocument, pk=pk)
    if request.method == "POST":
        progress, _ = PDFStudyProgress.objects.get_or_create(user=request.user, document=doc)
        progress.last_page_number = int(request.data.get("page_number", progress.last_page_number))
        progress.last_question_index = int(request.data.get("question_index", progress.last_question_index))
        progress.completed_count += 1
        progress.save(update_fields=["last_page_number", "last_question_index", "completed_count", "updated_at"])
        return api_response({"saved": True, "last_page": progress.last_page_number, "last_q": progress.last_question_index})
    return api_response(get_next_pdf_question_for_student(request.user, doc))



def _is_pdf_admin(user) -> bool:
    from apps.accounts.models import UserRole
    return bool(
        user.is_staff
        or user.is_superuser
        or UserRole.objects.filter(user=user, role__in=("super_admin", "admin", "SUPER_ADMIN", "ADMIN")).exists()
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def admin_pdf_folders_view(request):
    """Admin-only organized Class-wise & Exam-wise PDF Folder Manager (never mixes classes together)."""
    if not _is_pdf_admin(request.user):
        return api_response(success=False, error={"code": "FORBIDDEN", "message": "Admin access required."}, status=403)
    ensure_default_official_pdfs()

    folders_qs = (
        StudyPDFResource.objects.filter(is_active=True)
        .values("class_or_level", "exam_slug", "exam_name")
        .annotate(pdf_count=Count("id"))
        .order_by("class_or_level", "exam_slug")
    )
    folders = list(folders_qs)

    sel_class = (request.GET.get("class_or_level") or "").strip()
    sel_exam = (request.GET.get("exam_slug") or "").strip()
    sel_subject = (request.GET.get("subject_name") or "").strip()

    items_qs = StudyPDFResource.objects.filter(is_active=True)
    if sel_class:
        items_qs = items_qs.filter(class_or_level__iexact=sel_class)
    if sel_exam:
        items_qs = items_qs.filter(exam_slug__iexact=sel_exam)
    if sel_subject:
        items_qs = items_qs.filter(subject_name__icontains=sel_subject)

    resources = [
        {
            "id": str(r.id),
            "title": r.title,
            "exam_slug": r.exam_slug,
            "exam_name": r.exam_name,
            "class_or_level": r.class_or_level,
            "subject_name": r.subject_name,
            "pdf_url": r.pdf_url,
            "source_authority": r.source_authority,
            "is_official_public": r.is_official_public,
        }
        for r in items_qs[:150]
    ]
    return api_response({"folders": folders, "resources": resources, "total_pdfs": StudyPDFResource.objects.filter(is_active=True).count()})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def admin_add_pdf_resource_view(request):
    """Admin adds a PDF directly into a specific Class + Exam + Subject folder."""
    if not _is_pdf_admin(request.user):
        return api_response(success=False, error={"code": "FORBIDDEN", "message": "Admin access required."}, status=403)
    title = str(request.data.get("title") or "").strip()[:220]
    exam_slug = str(request.data.get("exam_slug") or "all-boards").strip().lower()[:64]
    exam_name = str(request.data.get("exam_name") or exam_slug.upper()).strip()[:120]
    class_or_level = str(request.data.get("class_or_level") or "Class 10").strip()[:64]
    subject_name = str(request.data.get("subject_name") or "All Subjects").strip()[:100]
    pdf_url = str(request.data.get("pdf_url") or "").strip()[:600]
    source_authority = str(request.data.get("source_authority") or "Admin Verified").strip()[:120]

    if not title or not pdf_url.startswith(("http://", "https://")):
        return api_response(
            success=False,
            error={"code": "VALIDATION_ERROR", "message": "Valid PDF Title aur https:// PDF URL zaroori hai."},
            status=400,
        )

    res = StudyPDFResource.objects.create(
        title=title,
        exam_slug=exam_slug,
        exam_name=exam_name,
        class_or_level=class_or_level,
        subject_name=subject_name,
        pdf_url=pdf_url,
        source_authority=source_authority,
        is_official_public=False,
        is_active=True,
    )
    return api_response(
        {
            "id": str(res.id),
            "title": res.title,
            "class_or_level": res.class_or_level,
            "exam_slug": res.exam_slug,
            "subject_name": res.subject_name,
            "pdf_url": res.pdf_url,
        },
        status=201,
    )


@api_view(["DELETE", "POST"])
@permission_classes([IsAuthenticated])
def admin_delete_pdf_resource_view(request, pk):
    """Admin soft-deletes a PDF resource from a folder."""
    if not _is_pdf_admin(request.user):
        return api_response(success=False, error={"code": "FORBIDDEN", "message": "Admin access required."}, status=403)
    res = get_object_or_404(StudyPDFResource, pk=pk)
    res.is_active = False
    res.save(update_fields=["is_active", "updated_at"])
    return api_response({"deleted": True, "id": str(res.id)})
