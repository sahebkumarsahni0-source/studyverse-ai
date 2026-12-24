from django.urls import path

from . import views

urlpatterns = [
    path("cache/stats/", views.cache_stats_view, name="ai-core-cache-stats"),
    path("cache/invalidate/", views.cache_invalidate_view, name="ai-core-cache-invalidate"),
    path("quotas/", views.provider_quotas_view, name="ai-core-quotas"),
    path("usage-summary/", views.usage_summary_view, name="ai-core-usage-summary"),
]
