"""Canonical RBAC Roles & Account Models (reconciling Parts 3, 18, 26 & Addendum A)."""
from __future__ import annotations

import uuid
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models

from apps.core.models import TimeStampedUUIDModel


class CanonicalRole(models.TextChoices):
    # End-user roles (Part 3 + Part 26)
    STUDENT = "student", "Student"
    PARENT = "parent", "Parent"
    TEACHER = "teacher", "Teacher"
    AFFILIATE = "affiliate", "Affiliate"
    # Content & Academic Review (Part 3 + Part 18)
    SUBJECT_EXPERT = "subject_expert", "Subject Expert"
    CONTENT_MANAGER = "content_manager", "Content Manager"
    EXAM_EDITOR = "exam_editor", "Exam Editor"
    CURRENT_AFFAIRS_EDITOR = "current_affairs_editor", "Current Affairs Editor"
    # Admin & Operations (Part 18 + Addendum A)
    SUPPORT_ADMIN = "support_admin", "Support Admin"
    FINANCE_ADMIN = "finance_admin", "Finance Admin"
    AI_MANAGER = "ai_manager", "AI Manager"
    MODERATOR = "moderator", "Moderator"
    SECURITY_ADMIN = "security_admin", "Security Admin"
    LOCALIZATION_MANAGER = "localization_manager", "Localization Manager"
    ANALYTICS_VIEWER = "analytics_viewer", "Analytics Viewer"
    SUPER_ADMIN = "super_admin", "Super Admin"


class AccountState(models.TextChoices):
    PENDING_VERIFICATION = "pending_verification", "Pending Verification"
    ACTIVE = "active", "Active"
    LIMITED = "limited", "Limited"
    SUSPENDED = "suspended", "Suspended"
    DEACTIVATED = "deactivated", "Deactivated"
    DELETED_PENDING = "deleted_pending", "Deleted Pending"
    DELETED = "deleted", "Deleted"


class UserManager(BaseUserManager):
    def create_user(self, email: str, password: str | None = None, **extra_fields):
        if not email:
            raise ValueError("Email address is required.")
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email: str, password: str | None = None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)
        extra_fields.setdefault("account_state", AccountState.ACTIVE)
        user = self.create_user(email, password, **extra_fields)
        UserRole.objects.get_or_create(user=user, role=CanonicalRole.SUPER_ADMIN)
        return user


class User(AbstractBaseUser, PermissionsMixin):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True, db_index=True)
    phone_number = models.CharField(max_length=20, unique=True, null=True, blank=True)
    full_name = models.CharField(max_length=150, blank=True)
    account_state = models.CharField(
        max_length=32, choices=AccountState.choices, default=AccountState.ACTIVE, db_index=True
    )
    is_minor = models.BooleanField(default=False)
    is_staff = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    mfa_enabled = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS: list[str] = []

    objects = UserManager()

    def has_role(self, role_code: str) -> bool:
        if self.is_superuser:
            return True
        return self.roles.filter(role=role_code, is_active=True).exists()

    def has_permission_code(self, perm_code: str) -> bool:
        if self.is_superuser or self.has_role(CanonicalRole.SUPER_ADMIN):
            return True
        active_roles = self.roles.filter(is_active=True).values_list("role", flat=True)
        return RolePermission.objects.filter(role__in=active_roles, permission_code=perm_code).exists()

    def __str__(self) -> str:
        return self.email


class UserRole(TimeStampedUUIDModel):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="roles")
    role = models.CharField(max_length=40, choices=CanonicalRole.choices, db_index=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ("user", "role")


class RolePermission(TimeStampedUUIDModel):
    role = models.CharField(max_length=40, choices=CanonicalRole.choices, db_index=True)
    permission_code = models.CharField(max_length=128, db_index=True)

    class Meta:
        unique_together = ("role", "permission_code")


class StudentProfile(TimeStampedUUIDModel):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="student_profile")
    target_exam_label = models.CharField(max_length=128, blank=True)
    preferred_language = models.CharField(max_length=16, default="hi")
    explanation_language = models.CharField(max_length=16, default="hinglish")
    board_or_class = models.CharField(max_length=64, blank=True)


class TeacherProfile(TimeStampedUUIDModel):
    """Unified Teacher/Instructor profile (consolidates Part 3 & Part 15)."""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="teacher_profile")
    subjects = models.JSONField(default=list)
    is_verified = models.BooleanField(default=False)


class ParentProfile(TimeStampedUUIDModel):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="parent_profile")
    preferred_language = models.CharField(max_length=16, default="hi")


class DeviceRegistry(TimeStampedUUIDModel):
    """Unified device registration (consolidates Part 20 NotificationDevice & Part 23 DeviceRegistration)."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="devices")
    device_id = models.CharField(max_length=128, db_index=True)
    platform = models.CharField(max_length=24)  # android, web, desktop
    push_token = models.CharField(max_length=512, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ("user", "device_id")
