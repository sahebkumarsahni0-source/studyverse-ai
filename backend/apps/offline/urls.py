from django.urls import path
from .views import (
    offline_vault_delete_view,
    offline_vault_list_create_view,
    offline_vault_toggle_mastered_view,
)

urlpatterns = [
    path("vault/", offline_vault_list_create_view, name="offline-vault-list-create"),
    path("vault/<uuid:item_id>/toggle-mastered/", offline_vault_toggle_mastered_view, name="offline-vault-toggle-mastered"),
    path("vault/<uuid:item_id>/delete/", offline_vault_delete_view, name="offline-vault-delete"),
]
