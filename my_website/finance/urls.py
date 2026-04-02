from django.urls import path
from . import views

urlpatterns = [
    path('', views.finance_dashboard, name='finance_dashboard'),
    path('paiements/', views.paiement_list, name='paiement_list'),
    path('paiements/nouveau/', views.paiement_form, name='paiement_create'),
    path('depenses/', views.depense_list, name='depense_list'),
    path('depenses/nouvelle/', views.depense_create, name='depense_create'),
    path('finance/monthly-summary/', views.monthly_summary, name='monthly_summary'),
    path('ajax/eleves-by-parent/', views.get_eleves_by_parent, name='eleves_by_parent'),
    path('ajax/parent-autocomplete/', views.parent_autocomplete, name='parent_autocomplete'),
    path('finance/impayes-parents/', views.unpaid_parents_list, name='unpaid_parents'),
    path('paiements/<int:pk>/modifier/', views.paiement_form, name='paiement_update'),
    path('depenses/<int:pk>/modifier/', views.depense_create, name='depense_update'),
]