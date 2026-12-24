from django.urls import path
from .views import list_languages

urlpatterns = [
    path("languages/", list_languages, name="list-languages"),
]
