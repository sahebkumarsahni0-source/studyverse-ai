from django.urls import path
from . import views

urlpatterns = [
    path("", views.my_notes, name="notes-list"),
    path("<uuid:pk>/", views.note_detail, name="notes-detail"),
    path("formulas/", views.formula_cards, name="notes-formulas"),
    path("flashcards/", views.my_flashcards, name="notes-flashcards"),
]
