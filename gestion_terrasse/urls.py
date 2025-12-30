# gestion_terrasse/urls.py

from django.urls import path
from . import views

app_name = "gestion_terrasse"

urlpatterns = [
    # -----------------------------
    # ACHATS
    # -----------------------------
    path('achats/', views.achat_list, name='achat_list'),
    path('achats/create/', views.achat_create, name='achat_create'),
    path('achats/<int:pk>/', views.achat_detail, name='achat_detail'),
    path('achats/<int:pk>/delete/', views.achat_delete, name='achat_delete'),

    # -----------------------------
    # COMMANDES
    # -----------------------------
    path('commandes/', views.commande_list, name='commande_list'),
    path('export/excel/', views.export_commandes_excel, name='export_commandes_excel'),
    path('export/pdf/', views.export_commandes_pdf, name='export_commandes_pdf'),
    path('commandes/create/', views.commande_create, name='commande_create'),
    path('commandes/<int:pk>/', views.commande_detail, name='commande_detail'),
    path('commandes/<int:pk>/delete/', views.commande_delete, name='commande_delete'),
    path('commande/<uuid:ticket_id>/', views.commande_detail_view, name='commande_detail_view'),  # vue détaillée
    path('commande/pdf/<uuid:ticket_id>/', views.commande_detail_pdf, name='commande_pdf'),  # 🔹 Important
     # 📄 Liste + recherche + filtres + pagination
    path('commandes/', views.bon_commandes_list, name='bon_commandes_list'),

    # 📄 Détail d’un bon de commande (par ticket)
    path('commandes/<str:ticket_id>/', views.bon_commandes_detail, name='bon_commandes_detail'),


    # -----------------------------
    # VENTES
    # -----------------------------
    path('vente/', views.vente_list, name='vente_list'),
    path('export/excel/<str:periode>/', views.export_ventes_excel, name='export_ventes_excel'),
    path('export/pdf/<str:periode>/', views.export_ventes_pdf, name='export_ventes_pdf'),
    path('vente/create/', views.vente_create, name='vente_create'),
    path('ventes/<int:pk>/', views.vente_detail, name='vente_detail'),
    path('vente/<uuid:ticket_id>/', views.vente_detail_view, name='vente_detail_view'),
    path('vente/pdf/<uuid:ticket_id>/', views.vente_detail_pdf, name='vente_detail_pdf'),
    path('vente/delete/<int:pk>/', views.vente_delete, name='vente_delete'),

    # -----------------------------
    # STOCK
    # -----------------------------
    path('stock/', views.stock_list, name='stock_list'),
]



