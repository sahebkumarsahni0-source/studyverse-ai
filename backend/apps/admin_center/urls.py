from django.urls import path
from . import views

urlpatterns = [
    path("overview/", views.admin_dashboard_overview, name="admin-center-overview"),
    path("users/", views.admin_users_list, name="admin-center-users"),
    path("users/<uuid:pk>/state/", views.admin_update_user_state, name="admin-center-user-state"),
    path("payments/", views.admin_payment_orders, name="admin-center-payments"),
    path("feature-flags/", views.admin_feature_flags, name="admin-center-feature-flags"),
    path("feature-flags/<uuid:pk>/", views.admin_update_feature_flag, name="admin-center-feature-flag-update"),
    path("audit-logs/", views.admin_audit_logs, name="admin-center-audit-logs"),
    path("security-threats/", views.admin_security_threats, name="admin-center-security-threats"),
    path("security-threats/<uuid:pk>/resolve/", views.admin_resolve_security_threat, name="admin-center-security-threat-resolve"),
    path("banners/", views.home_banners_view, name="admin-center-banners"),
    path("banners/<uuid:pk>/", views.delete_home_banner_view, name="admin-center-banner-delete"),
]
