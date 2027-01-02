from django.urls import path
from .important_hub import important_questions_hub_view
from .views import list_collections, list_questions

urlpatterns = [
    path("", list_questions, name="questions-list"),
    path("collections/", list_collections, name="questions-collections"),
    path("important-hub/", important_questions_hub_view, name="questions-important-hub"),
]
