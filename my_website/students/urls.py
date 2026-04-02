# students/urls.py

from django.urls import path
from . import views

urlpatterns = [
    path('ajouter/', views.ajouter_eleve, name='ajouter_eleve'),
    path('students/modifier/<int:id>/', views.ajouter_eleve, name='modifier_eleve'),
    path('liste/', views.liste_eleves, name='liste_eleves'),
    path('home/', views.home, name='home'),
    path('allergies-autocomplete/', views.allergies_autocomplete, name='allergies_autocomplete'),
    # Optional: make the list page the default when visiting /students/
    path('', views.liste_eleves, name='homestudents'),  # http://127.0.0.1:8000/students/
    path('students/<int:eleve_id>/supprimer/', views.supprimer_eleve, name='supprimer_eleve'),
]