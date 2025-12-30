from django.urls import path
from . import views
from .views import facture_pdf

app_name = 'gestion_hotel'

urlpatterns = [
    # Chambres
    path('chambres/', views.liste_chambres, name='liste_chambres'),
    path('chambres/create/', views.create_chambre, name='create_chambre'),
    path('chambre/<int:chambre_id>/', views.chambre_detail, name='chambre_detail'),
    path('chambre/<int:chambre_id>/edit/', views.chambre_edit, name='chambre_edit'),
    path('chambre/<int:chambre_id>/delete/', views.chambre_delete, name='chambre_delete'),

    # Réservations
    path('reservations/', views.liste_reservations, name='liste_reservations'),
    path('reservation/', views.reserver_chambre, name='reserver_chambre'),
    path('reservation/<int:reservation_id>/', views.reservation_detail, name='reservation_detail'),
    path('reservation/<int:reservation_id>/edit/', views.reservation_edit, name='reservation_edit'),
    path('reservation/<int:reservation_id>/delete/', views.reservation_delete, name='reservation_delete'),

    # Locations
    path('locations/', views.liste_locations, name='liste_locations'),
    path('location/', views.louer_chambre, name='louer_chambre'),
    path('location/<int:location_id>/', views.location_detail, name='location_detail'),
    path('location/<int:location_id>/edit/', views.location_edit, name='location_edit'),
    path('location/<int:location_id>/delete/', views.location_delete, name='location_delete'),

    # Facture
    path('facture/<int:location_id>/', views.facture, name='facture'),
    path('facture/pdf/<int:facture_id>/', facture_pdf, name='facture_pdf'),
]

