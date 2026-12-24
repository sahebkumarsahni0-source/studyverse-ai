"""DRF permission helpers using canonical RBAC permission codes."""
from rest_framework.permissions import BasePermission


def require_permission(perm_code: str):
    class HasCanonicalPermission(BasePermission):
        def has_permission(self, request, view) -> bool:
            user = request.user
            return bool(user and user.is_authenticated and user.has_permission_code(perm_code))

    HasCanonicalPermission.__name__ = f"Perm_{perm_code.replace('.', '_')}"
    return HasCanonicalPermission
