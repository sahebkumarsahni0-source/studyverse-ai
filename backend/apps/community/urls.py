from django.urls import path
from . import views

urlpatterns = [
    path("threads/", views.threads, name="community-threads"),
    path("threads/<uuid:pk>/replies/", views.thread_replies, name="community-thread-replies"),
    path("threads/<uuid:pk>/resolve/", views.mark_resolved, name="community-thread-resolve"),
    path("hub/", views.community_hub_view, name="community-hub"),
]
