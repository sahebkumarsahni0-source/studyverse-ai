import os
from django.core.management.base import BaseCommand
from apps.accounts.models import CanonicalRole, User, UserRole

class Command(BaseCommand):
    def handle(self, *args, **options):
        email = (os.environ.get("ADMIN_BOOTSTRAP_EMAIL") or "").strip().lower()
        password = (os.environ.get("ADMIN_BOOTSTRAP_PASSWORD") or "").strip()
        if not email or not password:
            return
        user, _ = User.objects.get_or_create(email=email, defaults={"full_name": "Saheb Admin"})
        user.is_staff = True
        user.is_superuser = True
        user.is_active = True
        user.account_state = "active"
        user.set_password(password)
        user.save()
        UserRole.objects.get_or_create(user=user, role=CanonicalRole.SUPER_ADMIN)
        self.stdout.write(f"Admin ready: {email}")
