# orders/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('menus/', views.menu_list, name='menus'),
    path('repas/create/', views.repas_create, name='repas_create'),
    path('repas/', views.repas_list, name='repas_list'),
    path('create/', views.menu_create, name='menu_create'),
    path('menus/<int:id>/modifier/', views.menu_create, name='edit_menu'),
    path('menus/<int:id>/supprimer/', views.delete_menu, name='delete_menu'),
    path('repas-autocomplete/', views.repas_autocomplete, name='repas_autocomplete'),
    path('repas/<int:pk>/update', views.repas_create, name='repas_create'),
    path('repas/<int:pk>/delete/', views.repas_delete, name='repas_delete'),

]