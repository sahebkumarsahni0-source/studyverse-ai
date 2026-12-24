from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated

from apps.accounts.models import User
from apps.core.responses import api_response
from .models import Assignment, AssignmentSubmission, ParentStudentLink


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def parent_links(request):
    if request.method == "GET":
        as_parent = list(ParentStudentLink.objects.filter(parent=request.user).values("id", "student_id", "status"))
        as_student = list(ParentStudentLink.objects.filter(student=request.user).values("id", "parent_id", "status"))
        return api_response({"as_parent": as_parent, "as_student": as_student})
    student_email = (request.data.get("student_email") or "").strip().lower()
    student = get_object_or_404(User, email=student_email)
    if student.id == request.user.id:
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "Cannot link to yourself."}, status=400)
    link, created = ParentStudentLink.objects.get_or_create(parent=request.user, student=student, defaults={"status": "pending"})
    return api_response({"id": str(link.id), "status": link.status, "created": created}, status=201 if created else 200)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def respond_parent_link(request, pk):
    # Strictly only the student can approve or revoke parent access
    link = get_object_or_404(ParentStudentLink, pk=pk, student=request.user)
    action = request.data.get("action")
    if action not in ("approved", "revoked"):
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "action must be approved or revoked."}, status=400)
    link.status = action
    link.save(update_fields=["status", "updated_at"])
    return api_response({"id": str(link.id), "status": link.status})


@api_view(["GET", "POST"])
@permission_classes([IsAuthenticated])
def assignments(request):
    if request.method == "GET":
        data = list(Assignment.objects.order_by("-created_at").values("id", "title", "assignment_type", "instructions", "due_at")[:50])
        return api_response({"assignments": data})
    title = (request.data.get("title") or "").strip()
    if not title:
        return api_response(success=False, error={"code": "VALIDATION_ERROR", "message": "title is required."}, status=400)
    a = Assignment.objects.create(
        teacher=request.user,
        title=title,
        assignment_type=request.data.get("assignment_type", "practice"),
        instructions=request.data.get("instructions", ""),
    )
    return api_response({"id": str(a.id), "title": a.title}, status=201)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def submit_assignment(request, pk):
    a = get_object_or_404(Assignment, pk=pk)
    sub = AssignmentSubmission.objects.create(
        assignment=a,
        student=request.user,
        answer_text=(request.data.get("answer_text") or "").strip(),
    )
    return api_response({"id": str(sub.id), "status": sub.status}, status=201)
