from django.urls import path
from . import views

urlpatterns = [
    path("parent-links/", views.parent_links, name="portals-parent-links"),
    path("parent-links/<uuid:pk>/respond/", views.respond_parent_link, name="portals-respond-link"),
    path("assignments/", views.assignments, name="portals-assignments"),
    path("assignments/<uuid:pk>/submit/", views.submit_assignment, name="portals-submit-assignment"),
]
