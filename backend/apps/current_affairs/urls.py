from django.urls import path
from . import views
from .hub import current_affairs_hub_view

urlpatterns = [
    path("articles/", views.list_articles, name="current-affairs-articles"),
    path("hub/", current_affairs_hub_view, name="current-affairs-hub"),
]
