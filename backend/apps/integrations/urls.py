from django.urls import path
from .views import (
    delete_integration_view,
    emergency_disable_view,
    list_integrations,
    list_providers_view,
    rotate_secret_view,
    test_connection_view,
    toggle_enabled_view,
    update_fallback_view,
)

urlpatterns = [
    path("providers/", list_providers_view, name="integrations-providers"),
    path("", list_integrations, name="integrations-list"),
    path("<uuid:pk>/toggle/", toggle_enabled_view, name="integrations-toggle"),
    path("<uuid:pk>/secrets/", rotate_secret_view, name="integrations-rotate-secret"),
    path("<uuid:pk>/test/", test_connection_view, name="integrations-test"),
    path("<uuid:pk>/fallback/", update_fallback_view, name="integrations-fallback"),
    path("<uuid:pk>/emergency-disable/", emergency_disable_view, name="integrations-emergency-disable"),
    path("<uuid:pk>/", delete_integration_view, name="integrations-delete"),
]
