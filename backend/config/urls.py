"""Root URL configuration for STUDYVERSE AI."""
from django.contrib import admin
from django.http import HttpResponse
from django.urls import include, path

from apps.core.views import health_check

def robots_txt(_request):
    return HttpResponse("User-agent: *\nDisallow: /admin/\nDisallow: /api/\n", content_type="text/plain")


urlpatterns = [
    path("robots.txt", robots_txt, name="robots-txt"),
    path("health/", health_check, name="health-check"),
    path("admin/", admin.site.urls),
    path("api/v1/core/", include("apps.core.urls")),
    path("api/v1/accounts/", include("apps.accounts.urls")),
    path("api/v1/search/", include("apps.search.urls")),
    path("api/v1/localization/", include("apps.localization.urls")),
    path("api/v1/integrations/", include("apps.integrations.urls")),
    path("api/v1/exams/", include("apps.exams.urls")),
    path("api/v1/questions/", include("apps.question_bank.urls")),
    path("api/v1/mock-tests/", include("apps.mock_tests.urls")),
    path("api/v1/ai-core/", include("apps.ai_core.urls")),
    path("api/v1/ai-teacher/", include("apps.ai_teacher.urls")),
    path("api/v1/ingestion/", include("apps.content_ingestion.urls")),
    path("api/v1/knowledge/", include("apps.knowledge_base.urls")),
    path("api/v1/pdf/", include("apps.pdf_processing.urls")),
    path("api/v1/admin-center/", include("apps.admin_center.urls")),
    path("api/v1/analytics/", include("apps.analytics.urls")),
    path("api/v1/answer-checker/", include("apps.answer_checker.urls")),
    path("api/v1/community/", include("apps.community.urls")),
    path("api/v1/current-affairs/", include("apps.current_affairs.urls")),
    path("api/v1/exam-intelligence/", include("apps.exam_intelligence.urls")),
    path("api/v1/notes/", include("apps.notes.urls")),
    path("api/v1/notifications/", include("apps.notifications.urls")),
    path("api/v1/offline/", include("apps.offline.urls")),
    path("api/v1/personalization/", include("apps.personalization.urls")),
    path("api/v1/portals/", include("apps.portals.urls")),
    path("api/v1/billing/", include("apps.billing.urls")),
    path("api/v1/rewards/", include("apps.rewards.urls")),
    path("api/v1/study-planner/", include("apps.study_planner.urls")),
    path("api/v1/support/", include("apps.support.urls")),
    path("api/v1/video-learning/", include("apps.video_learning.urls")),
]
