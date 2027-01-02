from django.urls import path
from . import views
from . import all_india_admin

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
    # All-India & Student-Gap Upgrade Admin Suite
    path("all-india/summary/", all_india_admin.admin_all_india_summary, name="admin-all-india-summary"),
    path("all-india/seed-catalog/", all_india_admin.admin_seed_all_india_catalog, name="admin-all-india-seed-catalog"),
    path("all-india/current-affairs/", all_india_admin.admin_current_affairs, name="admin-all-india-current-affairs"),
    path("all-india/current-affairs/<uuid:pk>/action/", all_india_admin.admin_current_affairs_action, name="admin-all-india-current-affairs-action"),
    path("all-india/community/", all_india_admin.admin_community_threads, name="admin-all-india-community"),
    path("all-india/community/<uuid:pk>/action/", all_india_admin.admin_community_thread_action, name="admin-all-india-community-action"),
    path("all-india/important-questions/", all_india_admin.admin_important_questions, name="admin-all-india-important-questions"),
    path("upload-media/", all_india_admin.admin_upload_media, name="admin-upload-media"),
    path("media/<str:filename>", all_india_admin.serve_uploaded_media, name="admin-serve-media"),
    path("all-india/ai-autopilot-run/", all_india_admin.admin_run_ai_autopilot, name="admin-ai-autopilot-run"),
    path("all-india/ai-autopilot-cron/", all_india_admin.cron_run_ai_autopilot, name="admin-ai-autopilot-cron"),
    path("all-india/backup-export/", all_india_admin.admin_backup_export, name="admin-backup-export"),
    path("all-india/backup-restore/", all_india_admin.admin_backup_restore, name="admin-backup-restore"),
]
