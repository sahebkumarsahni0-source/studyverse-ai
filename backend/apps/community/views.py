"""Student Community API: Subject-wise Discussion, Doubts, Study Groups, Study Partner Finder & Topper Tips."""
from __future__ import annotations

from django.db.models import Q
from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.core.responses import api_response
from apps.personalization.models import StudentLearningProfile
from .models import DoubtReply, DoubtThread

STUDY_GROUPS_CATALOG = [
    {"id": "grp-board-10-12", "name": "Class 10th & 12th Board Toppers", "subject": "Maths & Science", "focus": "NCERT + Board PYQs"},
    {"id": "grp-bpsc-bihar", "name": "BPSC & Bihar Police Mission", "subject": "Bihar GK & GS", "focus": "Daily Prelims + Mains"},
    {"id": "grp-ssc-rly", "name": "SSC CGL / CHSL & Railway Express", "subject": "Quant, Reasoning & GK", "focus": "Speed + Accuracy Drills"},
    {"id": "grp-neet-jee", "name": "NEET & JEE Problem Solvers", "subject": "Physics, Chem & Bio/Maths", "focus": "Formula + Numerical Doubts"},
]

TOPPER_TIPS = [
    {
        "id": "tip-1",
        "title": "Rule of 3 Revisions",
        "body": "Jo topic aaj padhein, use 24 ghante, 7 din aur 30 din baad zaroor revise karein — exam hall me 90% yaad rehta hai.",
    },
    {
        "id": "tip-2",
        "title": "Wrong-MCQ Mistake Notebook",
        "body": "Mock test dene se zyada zaroori hai galat hue sawaalon ko Offline Vault me save karke roz 15 minute revise karna.",
    },
    {
        "id": "tip-3",
        "title": "PYQ First Strategy",
        "body": "Naya chapter shuru karne se pehle uske pichhle 5 saal ke PYQs dekhein — aapko pata chalega examiner kya poochhta hai.",
    },
]


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def threads(request):
    if request.method == "GET":
        qs = DoubtThread.objects.select_related("author").filter(is_hidden=False).order_by("-created_at")
        q = (request.GET.get("q") or "").strip()
        if q:
            qs = qs.filter(Q(title__icontains=q) | Q(body__icontains=q))
        data = [
            {
                "id": str(t.id),
                "title": t.title,
                "body": t.body,
                "author_name": t.author.full_name or t.author.email.split("@")[0],
                "is_resolved": t.is_resolved,
                "reply_count": t.replies.count(),
                "created_at": t.created_at.isoformat(),
            }
            for t in qs[:50]
        ]
        return api_response({"threads": data})

    title = (request.data.get("title") or "").strip()
    body = (request.data.get("body") or "").strip()
    if not title or not body:
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "title and body are required."}, status=400)
    t = DoubtThread.objects.create(author=request.user, title=title, body=body, topic_id=request.data.get("topic_id") or None)
    return api_response({"id": str(t.id), "title": t.title}, status=201)


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def thread_replies(request, pk):
    thread = get_object_or_404(DoubtThread, pk=pk, is_hidden=False)
    if request.method == "GET":
        replies = [
            {
                "id": str(r.id),
                "author_name": r.author.full_name or r.author.email.split("@")[0],
                "body": r.body,
                "is_accepted_solution": r.is_accepted_solution,
                "created_at": r.created_at.isoformat(),
            }
            for r in thread.replies.select_related("author").order_by("created_at")
        ]
        return api_response({"thread_id": str(thread.id), "replies": replies})
    body = (request.data.get("body") or "").strip()
    if not body:
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "body is required."}, status=400)
    r = DoubtReply.objects.create(thread=thread, author=request.user, body=body)
    return api_response({"id": str(r.id), "body": r.body}, status=201)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def mark_resolved(request, pk):
    thread = get_object_or_404(DoubtThread, pk=pk, author=request.user)
    thread.is_resolved = True
    thread.save(update_fields=["is_resolved", "updated_at"])
    return api_response({"id": str(thread.id), "is_resolved": True})


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def community_hub_view(request):
    """Returns Study Groups, matched real Study Partners for same exam, and Topper Tips."""
    my_prof = StudentLearningProfile.objects.filter(user=request.user).first()
    target_exam = my_prof.selected_exam if my_prof else ""
    partners_qs = StudentLearningProfile.objects.select_related("user").exclude(user=request.user)
    if target_exam:
        partners_qs = partners_qs.filter(selected_exam=target_exam)
    partners = [
        {
            "name": p.user.full_name or p.user.email.split("@")[0],
            "exam": p.selected_exam or "General",
            "state": p.selected_state or "India",
            "class_or_board": p.class_or_board or "",
        }
        for p in partners_qs[:15]
    ]
    return api_response(
        {
            "study_groups": STUDY_GROUPS_CATALOG,
            "study_partners": partners,
            "topper_tips": TOPPER_TIPS,
            "matched_exam": target_exam,
        }
    )
