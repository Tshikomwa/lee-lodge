# gestion_restaurant/urls.py
from django.urls import path
from . import views

app_name = "gestion_restaurant"

urlpatterns = [
    path('ventes/', views.vente_list, name='vente_list'),
    path('ventes/ajouter/', views.vente_create, name='vente_create'),
    path('ventes/<int:pk>/', views.vente_detail, name='vente_detail'),
    path('ventes/<int:pk>/supprimer/', views.vente_delete, name='vente_delete'),
    path('ventes/<int:vente_id>/pdf/', views.vente_detail_pdf, name='vente_detail_pdf'),
]

