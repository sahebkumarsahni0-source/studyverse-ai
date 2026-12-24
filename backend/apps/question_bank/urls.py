from django.urls import path
from .views import list_collections, list_questions

urlpatterns = [
    path("", list_questions, name="questions-list"),
    path("collections/", list_collections, name="questions-collections"),
]
