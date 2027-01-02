from django.contrib.auth import authenticate, login, logout
from rest_framework import serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny, IsAuthenticated

from apps.core.responses import api_response
from .authentication import issue_auth_token
from .models import CanonicalRole, StudentProfile, User, UserRole


ADMIN_ROLES = {"ADMIN", "SUPER_ADMIN", "SUPERADMIN", "STAFF", "CONTENT_ADMIN"}


def _user_payload(user: User) -> dict:
    roles = list(user.roles.filter(is_active=True).values_list("role", flat=True))
    is_admin = bool(user.is_staff or user.is_superuser or any(r.upper() in ADMIN_ROLES for r in roles))
    return {
        "id": str(user.id),
        "email": user.email,
        "full_name": user.full_name,
        "account_state": user.account_state,
        "roles": roles,
        "is_staff": user.is_staff,
        "is_superuser": user.is_superuser,
        "is_admin": is_admin,
        "phone": getattr(user, "phone", ""),
        "mfa_enabled": user.mfa_enabled,
        "auth_token": issue_auth_token(user),
    }


class RegisterSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, min_length=8)
    full_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    preferred_language = serializers.CharField(max_length=16, required=False, default="hi")

    def validate_email(self, value: str) -> str:
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("An account with this email already exists.")
        return value.lower()


@api_view(["POST"])
@permission_classes([AllowAny])
def register_view(request):
    ser = RegisterSerializer(data=request.data)
    if not ser.is_valid():
        return api_response(
            success=False,
            error={"code": "VALIDATION_ERROR", "message": "Please check your registration details.", "details": ser.errors},
            status=400,
        )
    data = ser.validated_data
    user = User.objects.create_user(
        email=data["email"],
        password=data["password"],
        full_name=data.get("full_name", ""),
    )
    UserRole.objects.create(user=user, role=CanonicalRole.STUDENT)
    StudentProfile.objects.create(user=user, preferred_language=data.get("preferred_language", "hi"))
    # Auto-login newly registered student so they land straight in Student Dashboard
    login(request, user)
    return api_response(_user_payload(user), status=201)


@api_view(["POST"])
@permission_classes([AllowAny])
def login_view(request):
    email = (request.data.get("email") or "").strip().lower()
    password = request.data.get("password") or ""
    if not email or not password:
        return api_response(
            success=False,
            error={"code": "INVALID_CREDENTIALS", "message": "Email aur password dono zaroori hain."},
            status=400,
        )
    user = authenticate(request, email=email, password=password)
    if not user:
        candidate = User.objects.filter(email__iexact=email).first()
        if candidate and candidate.check_password(password):
            user = candidate
        elif not candidate:
            return api_response(
                success=False,
                error={"code": "ACCOUNT_NOT_FOUND", "message": "Is email se koi account nahi mila. Kripya email check karein ya naya account Register karein."},
                status=401,
            )
    if not user or user.account_state != "active":
        return api_response(
            success=False,
            error={"code": "INVALID_CREDENTIALS", "message": "Email ya password galat hai, ya account active nahi hai."},
            status=401,
        )
    login(request, user, backend="django.contrib.auth.backends.ModelBackend")
    return api_response(_user_payload(user))


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout_view(request):
    logout(request)
    return api_response({"logged_out": True})


@api_view(["GET", "PATCH"])
@permission_classes([IsAuthenticated])
def me_view(request):
    user = request.user
    if request.method == "PATCH":
        updated_fields = []
        if "full_name" in request.data:
            new_name = str(request.data.get("full_name") or "").strip()[:120]
            if not new_name:
                return api_response(success=False, error={"code": "INVALID_NAME", "message": "Name khali nahi ho sakta."}, status=400)
            user.full_name = new_name
            updated_fields.append("full_name")
        if "phone" in request.data:
            raw_phone = "".join(ch for ch in str(request.data.get("phone") or "") if ch.isdigit())
            if raw_phone and len(raw_phone) == 12 and raw_phone.startswith("91"):
                raw_phone = raw_phone[2:]
            if raw_phone and (len(raw_phone) != 10 or raw_phone[0] not in "6789"):
                return api_response(success=False, error={"code": "INVALID_PHONE", "message": "Valid 10-digit Indian mobile number dalein."}, status=400)
            if hasattr(user, "phone"):
                user.phone = raw_phone
                updated_fields.append("phone")
        if updated_fields:
            user.save(update_fields=updated_fields)
    return api_response(_user_payload(user))


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def export_my_data(request):
    """Owner-only personal data export (never exposes password hashes or other users' data)."""
    user = request.user
    from apps.ai_teacher.models import TeachingAttempt
    from apps.mock_tests.models import TestAttempt
    from apps.notes.models import Note
    from apps.notifications.models import Notification
    from apps.study_planner.models import StudyPlan

    payload = {
        "account": _user_payload(user),
        "counts": {
            "notes": Note.objects.filter(owner=user).count(),
            "study_plans": StudyPlan.objects.filter(user=user).count(),
            "teaching_attempts": TeachingAttempt.objects.filter(session__owner=user).count(),
            "mock_test_attempts": TestAttempt.objects.filter(user=user).count(),
            "notifications": Notification.objects.filter(user=user).count(),
        },
        "notes": list(Note.objects.filter(owner=user).values("id", "title", "body", "created_at")[:200]),
    }
    return api_response({"export": payload})


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def delete_account_request(request):
    """Play Store & privacy compliant account deletion request (audited, non-destructive until retention window)."""
    user = request.user
    reason = (request.data.get("reason") or "").strip()[:255]
    user.account_state = "deletion_requested"
    user.save(update_fields=["account_state"])
    from apps.security.models import AuditLog

    AuditLog.objects.create(
        actor=user,
        action="account.deletion_requested",
        target_module="accounts",
        target_id=str(user.pk),
        metadata={"reason": reason},
    )
    logout(request)
    return api_response({"account_state": "deletion_requested", "logged_out": True})
