from django.urls import path
from .views import public_flags

urlpatterns = [
    path("flags/", public_flags, name="public-flags"),
]
