# orders/urls.py


from django.urls import path
from . import views

urlpatterns = [
    path('create/', views.creer_commande, name='creer_commande'),
    path('api/eleves/search/', views.search_eleves, name='search_eleves'),
    path('liste/', views.liste_commandes, name='liste_commandes'),
    path('supprimer/<int:id>/', views.supprimer_commande, name='supprimer_commande'),
    path('commande/<int:commande_id>/servie/', views.marquer_servie, name='marquer_servie'),
    path('top-plats/', views.top_plats_par_ca, name='top_plats'),
    path('historique/', views.historique_actions, name='historique_actions'),
]