from django.urls import path

from . import control_center, views

urlpatterns = [
    path("cache/stats/", views.cache_stats_view, name="ai-core-cache-stats"),
    path("cache/invalidate/", views.cache_invalidate_view, name="ai-core-cache-invalidate"),
    path("quotas/", views.provider_quotas_view, name="ai-core-quotas"),
    path("usage-summary/", views.usage_summary_view, name="ai-core-usage-summary"),
    path("admin/control-center/", control_center.admin_ai_control_center, name="ai-core-admin-control-center"),
    path("admin/providers/<slug:slug>/configure/", control_center.admin_configure_ai_provider, name="ai-core-admin-provider-configure"),
    path("admin/providers/<slug:slug>/health-check/", control_center.admin_ai_health_check, name="ai-core-admin-provider-health"),
    path("admin/cost-savings/", control_center.admin_cost_savings_view, name="ai-core-admin-cost-savings"),
]
