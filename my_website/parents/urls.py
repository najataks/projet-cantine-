from django.urls import path
from . import views
from parents.views import CustomLoginView
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('home/', views.parent_home, name='parent_home'),
    path('repas-consommes/', views.repas_consommes, name='repas_consommes'),
    path('commander-menu/', views.commander_menu_parent, name='commander_menu_parent'),
    path('historique-commandes/', views.historique_commandes_complet, name='historique_commandes_complet'),
    path('historique-paiements/', views.historique_paiements_complet, name='historique_paiements_complet'),
   
]